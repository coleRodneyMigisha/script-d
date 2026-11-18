"""
    T20: student assessment viewing and submission flow.
"""
from urllib import response

from click import option
from markupsafe import escape
from openpyxl.styles.builtins import title

from scriptd.models import Answer, Assessment, CourseUnit, Submission, User, utcnow, Question
from datetime import timedelta

from .test_auth import STUDENT, login, logout, token


def valid_answers(assessment):
    answers = {}

    for question in assessment.questions:
        field = f"q_{question.id}"

        if question.type == "mcq":
            correct = next(option for option in question.options if option.is_correct)
            answers[field] = str(correct.id)

        elif question.type == "true_false":
            answers[field] = question.correct_answer

        elif question.type in ("exact_text", "numeric"):
            answers[field] = question.correct_answer

    return answers


def test_student_unit_page_links_only_published_assessments(client, seeded, db):
    login(client, *STUDENT)

    unit = db.session.query(CourseUnit).filter_by(code="CSC2101").one()
    quiz = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    html = client.get(f"/student/units/{unit.id}").get_data(as_text=True)

    assert f"/student/assessments/{quiz.id}" in html
    assert f"Week 3 quiz: SQL basics" in html
    assert f"Assignment 1: ER design" in html
    assert "Mid-semester exam" not in html


def test_student_can_open_published_assessment_and_see_question_controls(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    response = client.get(f"/student/assessments/{assessment.id}")

    assert response.status_code == 200

    html = response.get_data(as_text=True)
    assert assessment.title in html

    for question in assessment.questions:
        assert str(escape(question.body)) in html
        assert f'name="q_{question.id}"' in html

    question_types = {question.type for question in assessment.questions}
    assert {"mcq", "true_false", "exact_text", "numeric"} <= question_types

    mcq = next(q for q in assessment.questions if q.type == "mcq")
    assert html.count(f'name="q_{mcq.id}"') == len(mcq.options)

    true_false = next(q for q in assessment.questions if q.type == "true_false")
    assert f'value="true"' in html
    assert f'value="false"' in html

    exact_text = next(q for q in assessment.questions if q.type == "exact_text")
    assert f'id="q_{exact_text.id}"' in html
    assert f'name="q_{exact_text.id}"' in html

    numeric = next(q for q in assessment.questions if q.type == "numeric")
    assert f'id="q_{numeric.id}"' in html
    assert f'name="q_{numeric.id}"' in html


def test_draft_assessment_is_not_openable_by_student(client, seeded, db):
    login(client, *STUDENT)

    draft = db.session.query(Assessment).filter_by(title="Mid-semester exam").one()

    response = client.get(f"/student/assessments/{draft.id}")

    assert response.status_code in (403, 404)


def test_student_cannot_open_lecturer_assessment_pages(client, seeded):
    login(client, *STUDENT)

    assert client.get("/lecturer/assessments").status_code == 403


def test_student_can_submit_once_and_answers_are_saved(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(
        title="Week 3 quiz: SQL basics"
    ).one()

    data = valid_answers(assessment)
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data,
    )

    assert response.status_code == 302
    assert "/student/submissions/" in response.headers["Location"]

    submission = db.session.query(Submission).filter_by(
        assessment_id=assessment.id
    ).one()

    assert submission.submitted_at is not None
    assert submission.student.username == "student01"
    assert len(submission.answers) == len(assessment.questions)

    stored = {
        answer.question_id: answer.response
        for answer in submission.answers
    }

    for question in assessment.questions:
        assert stored[question.id] == data[f"q_{question.id}"]

    confirmation = client.get(response.headers["Location"])
    assert confirmation.status_code == 200
    assert "read-only" in confirmation.get_data(as_text=True)


def test_second_submission_is_rejected_and_first_answers_remain(
    client, seeded, db
):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(
        title="Week 3 quiz: SQL basics"
    ).one()

    data = valid_answers(assessment)
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    first = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data,
    )
    assert first.status_code == 302

    submission_before = db.session.query(Submission).filter_by(
        assessment_id=assessment.id
    ).one()

    answers_before = {
        answer.question_id: answer.response
        for answer in submission_before.answers
    }

    changed_data = dict(data)

    first_question = assessment.questions[0]
    if first_question.type == "mcq":
        other_option = next(
            option
            for option in first_question.options
            if str(option.id) != changed_data[f"q_{first_question.id}"]
        )
        changed_data[f"q_{first_question.id}"] = str(other_option.id)
    else:
        changed_data[f"q_{first_question.id}"] = ""

    second = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=changed_data,
    )

    assert second.status_code == 400

    submissions = db.session.query(Submission).filter_by(
        assessment_id=assessment.id
    ).all()
    assert len(submissions) == 1

    submission_after = submissions[0]
    answers_after = {
        answer.question_id: answer.response
        for answer in submission_after.answers
    }

    assert answers_after == answers_before


def test_late_submission_is_rejected_and_not_stored(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(
        title="Week 3 quiz: SQL basics"
    ).one()

    assessment.deadline = utcnow() - timedelta(minutes=1)
    db.session.commit()

    data = valid_answers(assessment)
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data,
    )

    assert response.status_code == 400

    submission = db.session.query(Submission).filter_by(
        assessment_id=assessment.id
    ).one_or_none()
    assert submission is None


def test_student_cannot_open_another_students_submission(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    data = valid_answers(assessment)
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data
    )
    assert response.status_code == 302

    submission = db.session.query(Submission).filter_by(assessment_id=assessment.id).one()

    logout(client)
    login(client, "student02", "student-demo")

    response = client.get(f"/student/submissions/{submission.id}")

    assert response.status_code == 404


def test_student_cannot_open_assessment_from_another_unit(client, seeded, db):
    login(client, "student15", "student-demo")

    assessment = db.session.query(Assessment).filter_by(title="Web basics check").one()

    response = client.get(f"/student/assessments/{assessment.id}")

    assert response.status_code == 404


def test_invalid_mcq_option_is_rejected(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    data = valid_answers(assessment)
    mcq = next(question for question in assessment.questions if question.type == "mcq")
    data[f"q_{mcq.id}"] = "999999"
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data
    )

    assert response.status_code == 400
    assert db.session.query(Submission).count() == 0


def test_invalid_numeric_answer_is_rejected(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    data = valid_answers(assessment)
    numeric = next(question for question in assessment.questions if question.type == "numeric")
    data[f"q_{numeric.id}"] = "1,000"
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data
    )

    assert response.status_code == 400
    assert db.session.query(Submission).count() == 0


def test_overlong_text_answer_is_rejected(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()

    data = valid_answers(assessment)
    exact_text = next(question for question in assessment.questions if question.type == "exact_text")
    data[f"q_{exact_text.id}"] = "x"*1001
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data
    )

    assert response.status_code == 400
    assert db.session.query(Submission).count() == 0


def test_submission_is_marked_immediately_and_total_is_recomputed(
    client, seeded, db
):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(
        title="Week 3 quiz: SQL basics"
    ).one()

    data = valid_answers(assessment)
    data["_csrf"] = token(client, f"/student/assessments/{assessment.id}")

    response = client.post(
        f"/student/assessments/{assessment.id}/submit",
        data=data,
    )

    assert response.status_code == 302

    student = db.session.query(User).filter_by(username="student01").one()

    submission = db.session.query(Submission).filter_by(
        assessment_id=assessment.id,
        student_id=student.id,
    ).one()

    assert submission.assessment.guide is not None

    guide_version = submission.assessment.guide.version
    assert guide_version == 1

    assert len(submission.answers) == len(assessment.questions)

    for answer in submission.answers:
        assert answer.auto_marks in (0, answer.question.marks)
        assert answer.guide_version == guide_version
        assert answer.override_marks is None

    assert submission.total_marks == sum(
        answer.auto_marks for answer in submission.answers
    )
