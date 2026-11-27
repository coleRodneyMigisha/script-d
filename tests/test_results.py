"""T23: results, override, CSV export and release (US-09 to US-12)."""
import csv
import io

import pytest
from markupsafe import escape

from scriptd.assessments import remark_assessment
from scriptd.models import Answer, Assessment, Submission, User

from .test_auth import LECTURER, STUDENT, choose_unit, login, logout, token

QUIZ = "Week 3 quiz: SQL basics"


@pytest.fixture
def lec(client, seeded):
    login(client, *LECTURER)
    choose_unit(client)
    return client


def quiz(db):
    return db.session.query(Assessment).filter_by(title=QUIZ).one()


def add_submission(db, username, right):
    """A marked submission built straight in the database."""
    a = quiz(db)
    student = db.session.query(User).filter_by(username=username).one()

    sub = Submission(
        assessment=a,
        student=student,
        answers=[
            Answer(
                question=q,
                response="my answer",
                auto_marks=q.marks if i < right else 0
            )
            for i, q in enumerate(a.questions)
        ]
    )

    sub.recompute_total()
    db.session.add(sub)
    db.session.commit()
    return sub


def override(client, answer, marks, reason):
    return client.post(
        f"/lecturer/answers/{answer.id}/override",
        data={
            "marks": marks,
            "reason": reason,
            "_csrf": token(client, "/lecturer/assessments")
        }
    )


def csv_rows(client, a):
    r = client.get(f"/lecturer/assessments/{a.id}/results.csv")
    assert r.status_code == 200
    kind = r.headers["Content-Type"].lower()
    assert kind.startswith("text/csv") and "utf-8" in kind
    body = r.get_data(as_text=True)
    return body, list(csv.DictReader(io.StringIO(body)))


# ---------------------------------------------------------------- US-09 view results
def test_results_table_lists_every_student_who_submitted(lec, db):
    a = quiz(db)
    add_submission(db, "student01", right=5)  # everything right
    add_submission(db, "student02", right=1)  # first answer only
    html = lec.get(f"/lecturer/assessments/{a.id}/results").get_data(as_text=True)
    assert "student01" in html and "student02" in html
    assert "student03" not in html  # did not submit
    assert str(a.total_marks) in html
    assert "100.0" in html
    assert f"{100 * a.questions[0].marks / a.total_marks:.1f}" in html


def test_script_page_shows_question_answer_correct_answer_and_marks(lec, db):
    sub = add_submission(db, "student02", right=1)
    html = lec.get(f"/lecturer/submissions/{sub.id}").get_data(as_text=True)
    for answer in sub.answers:
        assert str(escape(answer.question.body)) in html
    assert "my answer" in html
    assert "WHERE" in html and "DROP TABLE" in html and "Tuples" in html  # correct answers, from the guide


# ---------------------------------------------------------------- US-10 override
def test_override_accepts_zero_to_the_question_maximum(lec, db):
    sub = add_submission(db, "student02", right=0)
    answer = sub.answers[0]
    top = answer.question.marks
    assert override(lec, answer, top, "Accepted an equivalent answer").status_code == 302
    db.session.refresh(answer)
    db.session.refresh(sub)
    assert answer.override_marks == top and answer.override_reason == "Accepted an equivalent answer"
    assert answer.auto_marks == 0 and sub.total_marks == top
    assert override(lec, answer, 0, "Changed my mind").status_code == 302  # zero is allowed
    db.session.refresh(answer)
    db.session.refresh(sub)
    assert answer.override_marks == 0 and sub.total_marks == 0


@pytest.mark.parametrize("marks, reason", [("-1", "ok"), ("99", "ok"), ("1", ""), ("1", "   "), ("abc", "ok"), ("", "ok")])
def test_override_rejects_bad_input_and_changes_nothing(lec, db, marks, reason):
    sub = add_submission(db, "student02", right=0)
    answer = sub.answers[0]
    assert override(lec, answer, marks, reason).status_code == 400
    db.session.refresh(answer)
    db.session.refresh(sub)
    assert answer.override_marks is None and answer.override_reason is None
    assert sub.total_marks == 0


def test_overridden_answers_are_flagged_and_the_auto_mark_is_kept(lec, db):
    a = quiz(db)
    sub = add_submission(db, "student02", right=0)
    override(lec, sub.answers[0], 1, "Partly right")
    script = lec.get(f"/lecturer/submissions/{sub.id}").get_data(as_text=True)
    assert "(override)" in script and "Partly right" in script
    assert "Automatic mark: 0" in script
    table = lec.get(f"/lecturer/assessments/{a.id}/results").get_data(as_text=True)
    assert "(override)" in table


def test_remark_keeps_the_override_and_the_total_recalculates(lec, db):
    a = quiz(db)
    sub = add_submission(db, "student02", right=1)  # first answer auto-marked full
    answer = sub.answers[1]
    override(lec, answer, 1, "Accepted")
    db.session.expire_all()  # the override was saved by the request's own session; reload before re-marking
    remark_assessment(a)  # "my answer" is wrong everywhere, so every auto mark becomes 0
    db.session.commit()
    db.session.refresh(answer)
    db.session.refresh(sub)
    assert answer.override_marks == 1 and answer.auto_marks == 0
    assert sub.answers[0].auto_marks == 0
    assert sub.total_marks == 1


# ---------------------------------------------------------------- US-11 CSV
def test_csv_has_one_row_per_student_using_final_marks(lec, db):
    a = quiz(db)
    add_submission(db, "student01", right=5)
    s2 = add_submission(db, "student02", right=0)
    top = s2.answers[0].question.marks
    override(lec, s2.answers[0], top, "Accepted")
    body, rows = csv_rows(lec, a)
    assert list(rows[0].keys()) == ["username", "score", "total", "percentage", "submitted_at"]
    by_name = {r["username"]: r for r in rows}
    assert set(by_name) == {"student01", "student02"}
    assert by_name["student01"]["score"] == str(a.total_marks) and by_name["student01"]["percentage"] == "100.0"
    assert by_name["student02"]["score"] == str(top)  # the override, not the automatic 0
    assert by_name["student02"]["total"] == str(a.total_marks)
    assert by_name["student02"]["percentage"] == f"{100 * top / a.total_marks:.1f}"
    assert by_name["student02"]["submitted_at"]
    assert body.splitlines()[1].startswith('"')  # every field quoted


def test_csv_neutralises_spreadsheet_formulas(lec, db):
    a = quiz(db)
    sub = add_submission(db, "student01", right=1)
    sub.student.username = "=1+1"
    db.session.commit()
    _, rows = csv_rows(lec, a)
    cell = rows[0]["username"]
    assert not cell.startswith(("=", "+", "-", "@")) and "=1+1" in cell


def test_percentage_helper_guards_a_zero_total():
    from scriptd.results import percentage
    assert percentage(9, 9) == 100.0 and percentage(2, 9) == 22.2 and percentage(0, 0) == 0.0


def test_percentage_rounds_half_up():
    from scriptd.results import percentage
    assert percentage(1, 16) == 6.3   # 6.25 exactly: half-up, not half-to-even
    assert percentage(3, 16) == 18.8  # 18.75
    assert percentage(2, 9) == 22.2


# ---------------------------------------------------------------- US-12 release
def test_student_sees_a_waiting_message_until_results_are_released(lec, db):
    a = quiz(db)
    sub = add_submission(db, "student01", right=0)  # every answer wrong, so every correct answer is shown after release
    url = f"/student/submissions/{sub.id}/result"

    logout(lec, "/lecturer/")
    login(lec, *STUDENT)
    before = lec.get(url).get_data(as_text=True)
    assert "Submitted, awaiting results" in before
    assert "DROP TABLE" not in before  # no correct answers before release

    logout(lec, "/student/")
    login(lec, *LECTURER)
    choose_unit(lec)
    r = lec.post(f"/lecturer/assessments/{a.id}/release", data={"_csrf": token(lec, "/lecturer/assessments")})
    assert r.status_code == 302
    db.session.refresh(a)
    assert a.results_released is True

    logout(lec, "/lecturer/")
    login(lec, *STUDENT)
    after = lec.get(url).get_data(as_text=True)
    assert "Submitted, awaiting results" not in after
    assert f"0 / {a.total_marks}" in after and "DROP TABLE" in after  # score and correct answer


def test_student_cannot_read_another_students_result(lec, db):
    sub = add_submission(db, "student01", right=5)
    url = f"/student/submissions/{sub.id}/result"
    logout(lec, "/lecturer/")
    login(lec, "student02", "student-demo")
    assert lec.get(url).status_code == 404
    logout(lec, "/student/")
    login(lec, *STUDENT)
    assert lec.get(url).status_code == 200  # the owner can, so the 404 above is not just a missing route


# ---------------------------------------------------------------- Step 7: access control for the parameterised and POST routes
def protected_urls(a, sub):
    answer = sub.answers[0].id
    gets = [f"/lecturer/assessments/{a.id}/results",
            f"/lecturer/assessments/{a.id}/results.csv",
            f"/lecturer/submissions/{sub.id}"]
    posts = [f"/lecturer/assessments/{a.id}/release",
             f"/lecturer/answers/{answer}/override"]
    return gets, posts


def assert_nothing_changed(db, a, sub):
    db.session.expire_all()
    assert a.results_released is False
    assert sub.answers[0].override_marks is None


def test_anonymous_is_sent_to_login_from_every_results_route(client, seeded, db):
    a = quiz(db)
    sub = add_submission(db, "student01", right=5)
    gets, posts = protected_urls(a, sub)
    for url in gets:
        r = client.get(url)
        assert r.status_code == 302 and r.headers["Location"].startswith("/login"), url
    t = token(client)
    for url in posts:
        r = client.post(url, data={"_csrf": t, "marks": "1", "reason": "x"})
        assert r.status_code == 302 and r.headers["Location"].startswith("/login"), url
    assert_nothing_changed(db, a, sub)


def test_student_is_refused_every_results_route_and_nothing_changes(client, seeded, db):
    a = quiz(db)
    sub = add_submission(db, "student01", right=5)
    gets, posts = protected_urls(a, sub)
    login(client, *STUDENT)
    for url in gets:
        assert client.get(url).status_code == 403, url
    t = token(client, "/student/")
    for url in posts:
        assert client.post(url, data={"_csrf": t, "marks": "1", "reason": "x"}).status_code == 403, url
    assert_nothing_changed(db, a, sub)


def test_lecturer_is_refused_the_student_result_page(lec, db):
    sub = add_submission(db, "student01", right=5)
    assert lec.get(f"/student/submissions/{sub.id}/result").status_code == 403


def test_lecturer_cannot_reach_results_of_another_unit(lec, db):
    a = quiz(db)  # databases unit, CSC2101
    sub = add_submission(db, "student01", right=5)
    choose_unit(lec, "CSC2205")  # lecturer01 now works in the web unit
    gets, posts = protected_urls(a, sub)
    for url in gets:
        assert lec.get(url).status_code == 404, url
    t = token(lec, "/lecturer/")
    for url in posts:
        assert lec.post(url, data={"_csrf": t, "marks": "1", "reason": "x"}).status_code == 404, url
    assert_nothing_changed(db, a, sub)


def test_assessments_list_links_to_the_results_page(lec, db):
    a = quiz(db)
    html = lec.get("/lecturer/assessments").get_data(as_text=True)
    assert f"/lecturer/assessments/{a.id}/results" in html


def test_unit_page_shows_awaiting_release_until_results_are_released(lec, db):
    a = quiz(db)
    sub = add_submission(db, "student01", right=5)
    logout(lec, "/lecturer/")
    login(lec, *STUDENT)
    html = lec.get(f"/student/units/{a.course_unit_id}").get_data(as_text=True)
    assert "Awaiting results release" in html
    assert f"/student/submissions/{sub.id}/result" not in html
    a.results_released = True
    db.session.commit()
    html = lec.get(f"/student/units/{a.course_unit_id}").get_data(as_text=True)
    assert f"/student/submissions/{sub.id}/result" in html


# ----------------------------------------------------------------
# T24: Question and topic performance summaries
# ----------------------------------------------------------------

def test_performance_summaries_use_final_marks_and_question_percentages(
        lec, db):

    from scriptd.results import performance_summaries

    assessment = quiz(db)

    # Student 1 receives full automatic marks.
    submission_1 = add_submission(
        db,
        "student01",
        right=5
    )

    # Student 2 receives zero automatic marks.
    submission_2 = add_submission(
        db,
        "student02",
        right=0
    )

    # Override Student 2's first question to full marks.
    first_question = assessment.questions[0]

    first_answer = next(
        answer for answer in submission_2.answers
        if answer.question_id == first_question.id
    )

    response = override(
        lec,
        first_answer,
        first_answer.question.marks,
        "Accepted after lecturer review"
    )

    assert response.status_code == 302

    submissions = list(assessment.submissions)

    question_rows, topic_rows = performance_summaries(
        assessment,
        submissions
    )

    # Find the first question's summary.

    first_result = next(
        row for row in question_rows
        if row["question"].id == first_question.id
    )

    # Both students now have full marks for this question.
    assert first_result["response_count"] == 2
    assert first_result["average_marks"] == first_question.marks
    assert first_result["average_percent"] == 100.0

    # The other four questions have one full mark and one zero.
    other_results = [
        row for row in question_rows
        if row["question"].id != first_question.id
    ]

    assert len(other_results) == 4

    for result in other_results:
        assert result["response_count"] == 2
        assert result["average_percent"] == 50.0

    # The assessment has questions from two topics.
    # Topic averages are calculated from question percentages.
    topic_results = {
        row["topic"].week: row
        for row in topic_rows
    }

    # Week 3 contains three questions:
    # 100%, 50%, 50% = 66.7%.
    assert topic_results[3]["average_percent"] == 66.7

    # Week 1 contains two questions:
    # 50%, 50% = 50%.
    assert topic_results[1]["average_percent"] == 50.0


def test_performance_summaries_show_none_when_there_are_no_submissions(
        lec, db):

    from scriptd.results import performance_summaries

    assessment = quiz(db)

    question_rows, topic_rows = performance_summaries(
        assessment,
        []
    )

    # Every question remains visible, but has no average.
    assert len(question_rows) == len(assessment.questions)

    for row in question_rows:
        assert row["response_count"] == 0
        assert row["average_marks"] is None
        assert row["average_percent"] is None

    # Every topic remains visible, but has no average.
    assert len(topic_rows) == len(assessment.topics)

    for row in topic_rows:
        assert row["average_percent"] is None


def test_results_page_displays_question_and_topic_summaries(
        lec, db):

    assessment = quiz(db)

    add_submission(
        db,
        "student01",
        right=5
    )

    response = lec.get(
        f"/lecturer/assessments/{assessment.id}/results"
    )

    assert response.status_code == 200

    html = response.get_data(as_text=True)

    assert "Question performance" in html
    assert "Topic performance" in html
    assert "Average percentage" in html