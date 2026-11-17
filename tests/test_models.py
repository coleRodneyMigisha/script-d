"""Model constraints from docs/design.md section 1 (DM-1 to DM-9, integrity rules)."""
from datetime import datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from scriptd.models import (Answer, Assessment, CourseUnit, Option, Question, Submission, Topic, User)


def make_user(db, username="u1", role="student"):
    u = User(username=username, display_name=username, role=role)
    u.set_password("pw")
    db.session.add(u)
    db.session.flush()
    return u


def make_unit(db, code="U1"):
    unit = CourseUnit(code=code, name="Unit")
    db.session.add(unit)
    db.session.flush()
    return unit


def test_password_is_hashed(db):
    u = make_user(db)
    assert u.password_hash != "pw" and u.check_password("pw") and not u.check_password("PW")


def test_role_must_be_lecturer_or_student(db):
    with pytest.raises(IntegrityError):
        make_user(db, role="admin")


def test_username_is_unique(db):
    make_user(db, "same")
    with pytest.raises(IntegrityError):
        make_user(db, "same")


@pytest.mark.parametrize("week", [0, 16])
def test_topic_week_between_1_and_15(db, week):
    db.session.add(Topic(course_unit_id=make_unit(db).id, week=week, title="x"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_topic_title_required(db):
    db.session.add(Topic(course_unit_id=make_unit(db).id, week=1, title="   "))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_topic_used_by_a_question_cannot_be_deleted(db, seeded):
    """Integrity rule 5 / US-03 AC3."""
    topic = db.session.query(Topic).filter_by(course_unit_id=1, week=3).one()
    db.session.delete(topic)
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_question_marks_at_least_one(db):
    lec = make_user(db, "lec", "lecturer")
    t = Topic(course_unit_id=make_unit(db).id, week=1, title="t")
    db.session.add(Question(topic=t, author=lec, type="true_false", body="?", marks=0, correct_answer="true"))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_tolerance_only_on_numeric_questions(db):
    lec = make_user(db, "lec", "lecturer")
    t = Topic(course_unit_id=make_unit(db).id, week=1, title="t")
    db.session.add(Question(topic=t, author=lec, type="exact_text", body="?", marks=1, correct_answer="a",
                            tolerance=Decimal("0.1")))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_tolerance_is_stored_exactly(db):
    lec = make_user(db, "lec", "lecturer")
    q = Question(topic=Topic(course_unit_id=make_unit(db).id, week=1, title="t"), author=lec, type="numeric", body="?", marks=1,
                 correct_answer="9.81", tolerance=Decimal("0.01"))
    db.session.add(q)
    db.session.commit()
    db.session.expire_all()
    assert db.session.get(Question, q.id).tolerance == Decimal("0.01")


def test_mcq_guide_answer_is_the_correct_option_id(db):
    lec = make_user(db, "lec", "lecturer")
    q = Question(topic=Topic(course_unit_id=make_unit(db).id, week=1, title="t"), author=lec, type="mcq", body="?", marks=1,
                 options=[Option(position=1, text="a"), Option(position=2, text="b", is_correct=True)])
    db.session.add(q)
    db.session.flush()
    assert q.guide_answer() == str(q.options[1].id)


def test_option_position_between_1_and_6(db):
    lec = make_user(db, "lec", "lecturer")
    db.session.add(Question(topic=Topic(course_unit_id=make_unit(db).id, week=1, title="t"), author=lec, type="mcq", body="?", marks=1,
                            options=[Option(position=7, text="a", is_correct=True)]))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_deadline_must_be_after_opening(db):
    lec = make_user(db, "lec", "lecturer")
    now = datetime(2026, 11, 16, 9)
    db.session.add(Assessment(course_unit_id=make_unit(db).id, author=lec, type="test", title="t", opens_at=now, deadline=now))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_deadline_is_inclusive(db):
    """Design 2.4 and MT-18: accepted at the deadline, rejected one second after."""
    opens, deadline = datetime(2026, 11, 18, 5), datetime(2026, 11, 18, 14)
    a = Assessment(type="test", title="t", opens_at=opens, deadline=deadline)
    assert a.is_open(deadline) and a.is_open(opens)
    assert not a.is_open(deadline + timedelta(seconds=1)) and not a.is_open(opens - timedelta(seconds=1))


def test_one_submission_per_student_per_assessment(db, seeded):
    """DM-6 / US-06 AC4."""
    a = db.session.query(Assessment).filter_by(course_unit_id=1, type="test").one()
    s = db.session.query(User).filter_by(username="student01").one()
    db.session.add(Submission(assessment=a, student=s))
    db.session.commit()
    db.session.add(Submission(assessment=a, student=s))
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_override_needs_a_reason(db, seeded):
    """Integrity rule 4."""
    a = db.session.query(Assessment).filter_by(course_unit_id=1, type="test").one()
    s = db.session.query(User).filter_by(username="student02").one()
    q = a.questions[0]
    sub = Submission(assessment=a, student=s, answers=[Answer(question=q, response="x", auto_marks=0, override_marks=1)])
    db.session.add(sub)
    with pytest.raises(IntegrityError):
        db.session.commit()


def test_final_marks_prefer_override_and_total_recomputes(db, seeded):
    """R-5, R-6, DM-7, DM-9."""
    a = db.session.query(Assessment).filter_by(course_unit_id=1, type="test").one()
    s = db.session.query(User).filter_by(username="student03").one()
    q1, q2 = a.questions[:2]
    sub = Submission(assessment=a, student=s, answers=[
        Answer(question=q1, response="x", auto_marks=0, override_marks=q1.marks, override_reason="accepted"),
        Answer(question=q2, response="y", auto_marks=q2.marks),
    ])
    db.session.add(sub)
    assert sub.answers[0].final_marks == q1.marks and sub.answers[0].auto_marks == 0
    assert sub.recompute_total() == q1.marks + q2.marks
    db.session.commit()
