"""T36: system test. One run through the whole product with two browsers (lecturer and student)."""
import csv
import io
from datetime import timedelta

from scriptd.models import Answer, Assessment, GuideEntry, Submission, utcnow

from .test_auth import LECTURER, STUDENT, choose_unit, login, logout, token
from .test_submission import valid_answers

QUIZ = "Week 3 quiz: SQL basics"


def sign_in(browser, who, lecturer=False):
    """One browser, switched between people. The test app shares one login state, so two browsers would collide."""
    if browser.get("/login").status_code == 302:  # already signed in: sign out first
        logout(browser, home=browser.get("/login").headers["Location"])
    login(browser, *who)
    if lecturer:
        choose_unit(browser)
    return browser


def submit(browser, assessment, wrong_text=None):
    data = valid_answers(assessment)
    if wrong_text:  # replace the answer to the DROP TABLE question
        for q in assessment.questions:
            if q.type == "exact_text" and q.correct_answer == "DROP TABLE":
                data[f"q_{q.id}"] = wrong_text
    data["_csrf"] = token(browser, f"/student/assessments/{assessment.id}")
    return browser.post(f"/student/assessments/{assessment.id}/submit", data=data)


def test_full_flow_from_submission_to_released_result(app, db, seeded):
    browser = app.test_client()
    quiz = db.session.query(Assessment).filter_by(title=QUIZ).one()
    total = sum(q.marks for q in quiz.questions)

    # 1. Two students submit; the second gets the DROP TABLE question wrong.
    sign_in(browser, STUDENT)
    assert submit(browser, quiz).status_code == 302
    assert submit(browser, quiz).status_code in (400, 403, 409)  # no second attempt
    sign_in(browser, ("student02", "student-demo"))
    assert submit(browser, quiz, wrong_text="DELETE TABLE").status_code == 302

    # 2. Marked at once, deterministic, one submission each.
    subs = {s.student.username: s for s in db.session.query(Submission).filter_by(assessment_id=quiz.id)}
    assert subs["student01"].total_marks == total
    assert subs["student02"].total_marks == total - 2  # the DROP TABLE question is worth 2
    assert db.session.query(Submission).filter_by(assessment_id=quiz.id).count() == 2

    # 3. The lecturer sees both results and can export them.
    sign_in(browser, LECTURER, lecturer=True)
    lecturer = browser
    page = lecturer.get(f"/lecturer/assessments/{quiz.id}/results").get_data(as_text=True)
    assert "student01" in page and "student02" in page
    rows = list(csv.DictReader(io.StringIO(lecturer.get(f"/lecturer/assessments/{quiz.id}/results.csv").get_data(as_text=True))))
    assert len(rows) == 2

    # 4. Before release the student sees no correct answers.
    sign_in(browser, ("student02", "student-demo"))
    ben = browser
    before = ben.get(f"/student/submissions/{subs['student02'].id}/result").get_data(as_text=True)
    assert "DROP TABLE" not in before

    # 5. Override, then release.
    sign_in(browser, LECTURER, lecturer=True)
    wrong = next(a for a in subs["student02"].answers if a.auto_marks == 0)
    r = lecturer.post(f"/lecturer/answers/{wrong.id}/override",
                      data={"marks": 2, "reason": "Accepted as equivalent", "_csrf": token(lecturer, "/lecturer/assessments")})
    assert r.status_code == 302
    db.session.refresh(subs["student02"])
    assert subs["student02"].total_marks == total
    assert lecturer.post(f"/lecturer/assessments/{quiz.id}/release",
                         data={"_csrf": token(lecturer, "/lecturer/assessments")}).status_code == 302
    sign_in(browser, ("student02", "student-demo"))
    after = ben.get(f"/student/submissions/{subs['student02'].id}/result").get_data(as_text=True)
    assert "DELETE TABLE" in after  # now shows the student's answer; the override made it full marks

    # 6. Correcting the guide re-marks every submission and keeps the override.
    sign_in(browser, LECTURER, lecturer=True)
    entry = (db.session.query(GuideEntry).join(GuideEntry.question)
             .filter_by(correct_answer="DROP TABLE").filter(GuideEntry.guide == quiz.guide).one())
    r = lecturer.post(f"/lecturer/assessments/{quiz.id}/guide/{entry.id}",
                      data={"correct_answer": "TRUNCATE TABLE", "tolerance": "", "marks": str(entry.marks),
                            "_csrf": token(lecturer, f"/lecturer/assessments/{quiz.id}/guide")})
    assert r.status_code == 302
    for s in subs.values():
        db.session.refresh(s)
    assert subs["student01"].total_marks == total - 2   # her DROP TABLE answer no longer matches
    assert subs["student02"].total_marks == total       # the manual override survives


def test_late_submission_is_refused_by_the_server(app, db, seeded):
    ann = sign_in(app.test_client(), STUDENT)
    quiz = db.session.query(Assessment).filter_by(title=QUIZ).one()
    token_ = token(ann, f"/student/assessments/{quiz.id}")
    quiz.deadline = utcnow() - timedelta(minutes=1)
    db.session.commit()
    data = valid_answers(quiz)
    data["_csrf"] = token_
    assert ann.post(f"/student/assessments/{quiz.id}/submit", data=data).status_code in (400, 403, 409)
    assert db.session.query(Submission).filter_by(assessment_id=quiz.id).count() == 0


def test_student_never_sees_the_guide(app, db, seeded):
    ann = sign_in(app.test_client(), STUDENT)
    quiz = db.session.query(Assessment).filter_by(title=QUIZ).one()
    assert ann.get(f"/lecturer/assessments/{quiz.id}/guide").status_code == 403