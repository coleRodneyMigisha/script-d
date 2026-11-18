"""T21: marking guide creation, validation, correction and access control."""

import pytest

from scriptd.models import (
    Answer,
    Assessment,
    CourseUnit,
    GuideEntry,
    MarkingGuide,
    Question,
    Submission,
    Topic,
    User
)
from markupsafe import escape

from .test_auth import STUDENT, login, choose_unit, token


OPENS = "2030-03-04T08:00"
DEADLINE = "2030-03-06T17:00"


@pytest.fixture
def lecturer(client, seeded):
    login(client, "lecturer01", "lecturer-demo")
    choose_unit(client)
    return client


def topic_id(db, week):
    return db.session.query(Topic).filter_by(
        course_unit_id=1,
        week=week,
    ).one().id


def question_id(db, body_prefix):
    return db.session.query(Question).filter(
        Question.body.like(f"{body_prefix}%")
    ).one().id


def publish_assessment(client, db, questions, title="Guide test"):
    response = client.post(
        "/lecturer/assessments/new",
        data={
            "_csrf": token(client, "/lecturer/assessments"),
            "action": "publish",
            "type": "test",
            "title": title,
            "opens": OPENS,
            "deadline": DEADLINE,
            "topics": [str(topic_id(db, 3))],
            "questions": [str(question_id(db, prefix)) for prefix in questions],
        },
    )
    return response


def latest_assessment(db):
    return db.session.query(Assessment).order_by(
        Assessment.id.desc()
    ).first()


def test_publishing_builds_one_complete_guide(lecturer, db):
    response = publish_assessment(
        lecturer,
        db,
        [
            "Which clause filters rows?",
            "Name the command that removes",
            "Table t has 12 rows",
        ],
    )

    assert response.status_code == 302

    assessment = latest_assessment(db)

    assert assessment.status == "published"
    assert assessment.guide is not None
    assert assessment.guide.version == 1
    assert len(assessment.guide.entries) == len(assessment.questions)

    entries = {
        entry.question_id: entry
        for entry in assessment.guide.entries
    }

    for question in assessment.questions:
        entry = entries[question.id]

        assert entry.correct_answer == question.guide_answer()
        assert entry.tolerance == question.tolerance
        assert entry.marks == question.marks


def test_broken_mcq_cannot_be_published_and_question_is_named(
    lecturer, db
):
    mcq = db.session.query(Question).filter(
        Question.type == "mcq"
    ).first()

    for option in mcq.options:
        option.is_correct = False
    db.session.commit()

    response = lecturer.post(
        "/lecturer/assessments/new",
        data={
            "_csrf": token(lecturer, "/lecturer/assessments"),
            "action": "publish",
            "type": "test",
            "title": "Broken MCQ guide",
            "opens": OPENS,
            "deadline": DEADLINE,
            "topics": [str(mcq.topic_id)],
            "questions": [str(mcq.id)],
        },
    )

    assert response.status_code == 400

    html = response.get_data(as_text=True)
    assert mcq.body in html
    assert "correct answer" in html.lower()

    assessment = latest_assessment(db)
    assert assessment.title != "Broken MCQ guide"
    assert db.session.query(MarkingGuide).count() == 3


def test_numeric_question_without_answer_cannot_be_published(
    lecturer, db
):
    numeric = db.session.query(Question).filter(
        Question.type == "numeric"
    ).first()

    numeric.correct_answer = None
    db.session.commit()

    response = lecturer.post(
        "/lecturer/assessments/new",
        data={
            "_csrf": token(lecturer, "/lecturer/assessments"),
            "action": "publish",
            "type": "test",
            "title": "Missing numeric answer",
            "opens": OPENS,
            "deadline": DEADLINE,
            "topics": [str(numeric.topic_id)],
            "questions": [str(numeric.id)],
        },
    )

    assert response.status_code == 400

    html = response.get_data(as_text=True)
    assert str(escape(numeric.body)) in html
    assert "answer" in html.lower()

    assert db.session.query(Assessment).filter_by(
        title="Missing numeric answer"
    ).one_or_none() is None


def test_lecturer_can_view_and_correct_a_guide_entry(lecturer, db):
    response = publish_assessment(
        lecturer,
        db,
        ["Name the command that removes"],
        title="Correction test",
    )
    assert response.status_code == 302

    assessment = latest_assessment(db)
    entry = assessment.guide.entries[0]

    guide_page = lecturer.get(
        f"/lecturer/assessments/{assessment.id}/guide"
    )

    assert guide_page.status_code == 200

    html = guide_page.get_data(as_text=True)
    assert entry.question.body in html
    assert entry.correct_answer in html
    assert str(entry.marks) in html

    original_version = assessment.guide.version

    correction = lecturer.post(
        f"/lecturer/assessments/{assessment.id}/guide/{entry.id}",
        data={
            "_csrf": token(
                lecturer,
                f"/lecturer/assessments/{assessment.id}/guide",
            ),
            "correct_answer": "TRUNCATE TABLE",
            "tolerance": "",
            "marks": str(entry.marks),
        },
    )

    assert correction.status_code == 302

    db.session.refresh(assessment.guide)
    db.session.refresh(entry)

    assert entry.correct_answer == "TRUNCATE TABLE"
    assert assessment.guide.version == original_version + 1


def test_student_cannot_view_a_marking_guide(client, seeded, db):
    login(client, *STUDENT)

    assessment = db.session.query(Assessment).filter_by(
        title="Week 3 quiz: SQL basics"
    ).one()

    response = client.get(
        f"/lecturer/assessments/{assessment.id}/guide"
    )

    assert response.status_code == 403


def test_guide_correction_rejects_zero_marks(lecturer, db):
    response = publish_assessment(
        lecturer,
        db,
        ["Name the command that removes"],
        title="Invalid marks test",
    )
    assert response.status_code == 302

    assessment = latest_assessment(db)
    entry = assessment.guide.entries[0]

    original_version = assessment.guide.version
    original_marks = entry.marks

    response = lecturer.post(
        f"/lecturer/assessments/{assessment.id}/guide/{entry.id}",
        data={
            "_csrf": token(
                lecturer,
                f"/lecturer/assessments/{assessment.id}/guide",
            ),
            "correct_answer": entry.correct_answer,
            "tolerance": "",
            "marks": "0",
        },
    )

    assert response.status_code == 400

    db.session.refresh(assessment.guide)
    db.session.refresh(entry)

    assert assessment.guide.version == original_version
    assert entry.marks == original_marks


def test_numeric_guide_correction_rejects_invalid_tolerance(lecturer, db):
    response = publish_assessment(
        lecturer,
        db,
        ["Table t has 12 rows"],
        title="Invalid tolerance test",
    )
    assert response.status_code == 302

    assessment = latest_assessment(db)
    entry = assessment.guide.entries[0]

    original_version = assessment.guide.version
    original_tolerance = entry.tolerance

    response = lecturer.post(
        f"/lecturer/assessments/{assessment.id}/guide/{entry.id}",
        data={
            "_csrf": token(
                lecturer,
                f"/lecturer/assessments/{assessment.id}/guide",
            ),
            "correct_answer": "8",
            "tolerance": "not-a-number",
            "marks": str(entry.marks),
        },
    )

    assert response.status_code == 400

    db.session.refresh(assessment.guide)
    db.session.refresh(entry)

    assert assessment.guide.version == original_version
    assert entry.tolerance == original_tolerance


def test_mcq_guide_correction_rejects_option_from_another_question(
    lecturer, db
):
    response = publish_assessment(
        lecturer,
        db,
        ["Which clause filters rows?"],
        title="Foreign option test",
    )
    assert response.status_code == 302

    assessment = latest_assessment(db)
    entry = assessment.guide.entries[0]

    current_question = entry.question

    foreign_question = db.session.query(Question).filter(
        Question.type == "mcq",
        Question.id != current_question.id,
    ).first()

    foreign_option = foreign_question.options[0]

    original_version = assessment.guide.version
    original_answer = entry.correct_answer

    response = lecturer.post(
        f"/lecturer/assessments/{assessment.id}/guide/{entry.id}",
        data={
            "_csrf": token(
                lecturer,
                f"/lecturer/assessments/{assessment.id}/guide",
            ),
            "correct_answer": str(foreign_option.id),
            "tolerance": "",
            "marks": str(entry.marks),
        },
    )

    assert response.status_code == 400

    db.session.refresh(assessment.guide)
    db.session.refresh(entry)

    assert assessment.guide.version == original_version
    assert entry.correct_answer == original_answer


def test_remark_assessment_updates_auto_marks_but_preserves_overrides(
    lecturer, db
):
    response = publish_assessment(
        lecturer,
        db,
        ["Name the command that removes"],
        title="Re-mark test",
    )
    assert response.status_code == 302

    assessment = latest_assessment(db)
    question = assessment.questions[0]
    entry = assessment.guide.entries[0]

    student = db.session.query(
        User
    ).filter_by(username="student01").one()

    submission = Submission(
        assessment_id=assessment.id,
        student_id=student.id,
        answers=[
            Answer(
                question_id=question.id,
                response="DROP TABLE",
                auto_marks=question.marks,
                guide_version=assessment.guide.version,
            )
        ],
    )
    submission.recompute_total()
    db.session.add(submission)
    db.session.commit()

    old_version = assessment.guide.version

    entry.correct_answer = "TRUNCATE TABLE"
    assessment.guide.version += 1
    db.session.commit()

    from scriptd.assessments import remark_assessment

    remark_assessment(assessment)
    db.session.commit()

    db.session.refresh(submission)
    db.session.refresh(submission.answers[0])

    answer = submission.answers[0]

    assert answer.auto_marks == 0
    assert answer.guide_version == old_version + 1
    assert submission.total_marks == 0

    answer.override_marks = question.marks
    answer.override_reason = "Lecturer accepted equivalent command"
    db.session.commit()

    entry.correct_answer = "DROP TABLE"
    assessment.guide.version += 1

    remark_assessment(assessment)
    db.session.commit()

    db.session.refresh(submission)
    db.session.refresh(submission.answers[0])

    answer = submission.answers[0]

    assert answer.auto_marks == question.marks
    assert answer.override_marks == question.marks
    assert submission.total_marks == question.marks
