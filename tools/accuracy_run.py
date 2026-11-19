"""
T25 steps 4 and 6: load the 30 synthetic submissions through the real submit route and export the stored marks.

Run from the project root, inside spm_venv:
    python tools/accuracy_run.py evidence/2026-11-19

Uses a throw-away database in a temp folder, never instance/scriptd.sqlite. The assessment is built with the
models (as seed.py does); every answer set goes through POST /student/assessments/<id>/submit with the test client.
Writes engine_marks.csv, direct_invalid_marks.csv and determinism.txt to the folder given.
"""
import csv
import re
import sys
import tempfile
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from accuracy_set import DIRECT_INVALID, ITEMS, submissions  # noqa: E402
from scriptd import create_app  # noqa: E402
from scriptd.assessments import remark_assessment  # noqa: E402
from scriptd.extensions import db  # noqa: E402
from scriptd.marking import mark_answer  # noqa: E402
from scriptd.models import (Answer, Assessment, AssessmentQuestion, CourseUnit, Option, Question,  # noqa: E402
                            Submission, Topic, User, build_guide, utcnow)

PASSWORD = "t25-synthetic"


def build_assessment():
    """One published, open assessment of the 10 items, and 30 synthetic students enrolled in its unit."""
    lecturer = User(username="t25lecturer", display_name="T25 Lecturer", role="lecturer")
    lecturer.set_password(PASSWORD)
    students = []
    for n in [*range(1, 31), 31]:  # sub31 only checks that the route refuses invalid numerics; it never submits
        s = User(username=f"sub{n:02d}", display_name=f"Synthetic Student {n:02d}", role="student")
        s.set_password(PASSWORD)
        students.append(s)
    unit = CourseUnit(code="T25", name="T25 accuracy test", lecturers=[lecturer], students=students)
    topic = Topic(course_unit=unit, week=1, title="T25 objective items")
    db.session.add_all([lecturer, *students, unit, topic])

    questions = {}
    for item, (qtype, marks, answer, tolerance, body, options) in ITEMS.items():
        q = Question(topic=topic, author=lecturer, type=qtype, body=body, marks=marks)
        if qtype == "mcq":
            q.options = [Option(position=i, text=t, is_correct=(str(i) == answer))
                         for i, t in enumerate(options, 1)]
        elif qtype == "numeric":
            q.correct_answer, q.tolerance = answer, Decimal(tolerance)
        else:
            q.correct_answer = answer
        questions[item] = q
    db.session.add_all(questions.values())
    db.session.flush()

    now = utcnow()
    a = Assessment(course_unit=unit, author=lecturer, type="test", title="T25 accuracy test", status="published",
                   opens_at=now - timedelta(hours=1), deadline=now + timedelta(days=1), topics=[topic])
    a.items = [AssessmentQuestion(question=questions[i], position=i) for i in ITEMS]
    db.session.add(a)
    db.session.flush()
    build_guide(a)
    db.session.commit()
    return a.id


def token(client, path):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="_csrf" value="([^"]+)"', html).group(1)


def main(out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="t25_")
    app = create_app({"TESTING": True, "SECRET_KEY": "t25",
                      "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000",
                      "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp}/t25.sqlite"})
    lines = []

    with app.app_context():
        db.create_all()
        aid = build_assessment()
        assessment = db.session.get(Assessment, aid)
        qid = {item: assessment.items[item - 1].question_id for item in ITEMS}
        item_of = {v: k for k, v in qid.items()}
        option_id = {item: {o.position: str(o.id) for o in assessment.items[item - 1].question.options}
                     for item, spec in ITEMS.items() if spec[0] == "mcq"}

        # group the 300 answers by submission
        by_sub = {}
        for sub, item, response, _ in submissions():
            by_sub.setdefault(sub, {})[item] = response

        client = app.test_client()
        for sub, answers in by_sub.items():
            r = client.post("/login", data={"username": sub, "password": PASSWORD, "_csrf": token(client, "/login")})
            assert r.status_code == 302, f"login failed for {sub}"
            form = {"_csrf": token(client, f"/student/assessments/{aid}")}
            for item, response in answers.items():
                if ITEMS[item][0] == "mcq" and response:
                    response = option_id[item][int(response)]  # position in the CSV, option id on the wire
                form[f"q_{qid[item]}"] = response
            r = client.post(f"/student/assessments/{aid}/submit", data=form)
            assert r.status_code == 302, f"{sub}: submit returned {r.status_code}"
            client.post("/logout", data={"_csrf": token(client, "/student/")})

        # step 4: export the stored auto_marks
        rows = (db.session.query(User.username, Answer.question_id, Answer.response, Answer.auto_marks)
                .join(Submission, Submission.student_id == User.id)
                .join(Answer, Answer.submission_id == Submission.id).all())
        stored = {(u, item_of[q]): (resp, auto) for u, q, resp, auto in rows}
        with open(out / "engine_marks.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow(["submission", "item", "response", "engine mark"])
            for (u, item), (resp, auto) in sorted(stored.items()):
                w.writerow([u, item, resp, auto])
        lines.append(f"submissions stored: {len({u for u, _ in stored})}, answers stored: {len(stored)}")

        # step 6: determinism
        def mark_all():
            return {(u, item): mark_answer(ITEMS[item][0], resp, assessment.guide.entry_for(qid[item]))
                    for (u, item), (resp, _) in stored.items()}

        first, second = mark_all(), mark_all()
        lines.append(f"marking function, run 1 vs run 2: {'identical' if first == second else 'DIFFERENT'}"
                     f" ({len(first)} answers)")
        lines.append("marking function vs stored auto_marks: "
                     + ("identical" if first == {k: v[1] for k, v in stored.items()} else "DIFFERENT"))

        totals_before = {s.student.username: s.total_marks for s in assessment.submissions}
        remark_assessment(assessment)
        db.session.commit()
        after = {(a.submission.student.username, item_of[a.question_id]): a.auto_marks
                 for s in assessment.submissions for a in s.answers}
        totals_after = {s.student.username: s.total_marks for s in assessment.submissions}
        lines.append("remark_assessment vs stored auto_marks: "
                     + ("identical" if after == {k: v[1] for k, v in stored.items()} else "DIFFERENT"))
        lines.append("totals before vs after remark_assessment: "
                     + ("identical" if totals_before == totals_after else "DIFFERENT"))

        # numeric responses the route rejects (400): marking function only, run twice
        bad = []
        for item, response in DIRECT_INVALID:
            entry = assessment.guide.entry_for(qid[item])
            m1 = mark_answer(ITEMS[item][0], response, entry)
            m2 = mark_answer(ITEMS[item][0], response, entry)
            bad.append((item, response, m1, m2))
        with open(out / "direct_invalid_marks.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f, quoting=csv.QUOTE_ALL)
            w.writerow(["item", "response", "engine mark"])
            w.writerows((i, r, m1) for i, r, m1, _ in bad)
        lines.append("invalid numeric responses, run 1 vs run 2: "
                     + ("identical" if all(b[2] == b[3] for b in bad) else "DIFFERENT") + f" ({len(bad)} responses)")

        # the route must refuse them with 400, so they can never be stored (sub31 stays unsubmitted)
        client.post("/login", data={"username": "sub31", "password": PASSWORD, "_csrf": token(client, "/login")})
        refused = 0
        for item, response in DIRECT_INVALID:
            form = {"_csrf": token(client, f"/student/assessments/{aid}")}
            form[f"q_{qid[item]}"] = response
            if client.post(f"/student/assessments/{aid}/submit", data=form).status_code == 400:
                refused += 1
        lines.append(f"invalid numeric responses refused by the submit route with 400: {refused} of {len(DIRECT_INVALID)}")
        lines.append(f"submissions stored after the refusals: {db.session.query(Submission).count()}")

    (out / "determinism.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "evidence/2026-11-19")
