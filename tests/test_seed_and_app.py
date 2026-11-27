"""Seed data (NFR-02) and the app skeleton (NFR-01)."""
from datetime import datetime

import pytest

from scriptd.models import Assessment, MarkingGuide, Question, User
from scriptd.seed import QUESTIONS, has_data, seed

from .conftest import SEED_DAY


def test_seed_counts(seeded):
    assert seeded == {"users": 22, "units": 2, "registration numbers": 8, "topics": 9, "questions": 21, "assessments": 4, "guides": 3}


def test_seed_refuses_a_database_with_data(db, seeded):
    assert has_data()
    with pytest.raises(RuntimeError):
        seed(SEED_DAY)


def test_two_lecturers_and_twenty_students_with_working_passwords(db, seeded):
    lecturers = db.session.query(User).filter_by(role="lecturer").all()
    students = db.session.query(User).filter_by(role="student").all()
    assert len(lecturers) == 2 and len(students) == 20
    assert lecturers[0].check_password("lecturer-demo")
    assert students[0].check_password("student-demo")


def test_all_four_question_types_seeded(db, seeded):
    types = {q.type for q in db.session.query(Question)}
    assert types == {"mcq", "true_false", "exact_text", "numeric"}


def test_every_mcq_has_exactly_one_correct_option(db, seeded):
    for q in db.session.query(Question).filter_by(type="mcq"):
        assert 2 <= len(q.options) <= 6
        assert sum(o.is_correct for o in q.options) == 1


def test_all_three_assessment_types_and_statuses(db, seeded):
    rows = {a.type: a.status for a in db.session.query(Assessment)}
    assert rows == {"test": "published", "assignment": "published", "exam": "draft"}


def test_assessment_questions_come_from_its_topics(db, seeded):
    """US-05 AC2."""
    for a in db.session.query(Assessment):
        topic_ids = {t.id for t in a.topics}
        assert a.questions and all(q.topic_id in topic_ids for q in a.questions)


def test_published_assessments_have_a_complete_guide(db, seeded):
    """US-07 AC2, DM-4, integrity rule 2."""
    for a in db.session.query(Assessment).filter_by(status="published"):
        g = a.guide
        assert g is not None and g.version == 1
        assert {e.question_id for e in g.entries} == {q.id for q in a.questions}
        for e in g.entries:
            assert e.correct_answer and e.marks == e.question.marks and e.tolerance == e.question.tolerance
    assert db.session.query(Assessment).filter_by(status="draft").one().guide is None


def test_guide_mcq_answer_points_at_the_correct_option(db, seeded):
    g = db.session.query(MarkingGuide).first()
    for e in g.entries:
        if e.question.type == "mcq":
            option = next(o for o in e.question.options if str(o.id) == e.correct_answer)
            assert option.is_correct


def test_seed_dates_are_utc_from_east_africa_time(db):
    seed(SEED_DAY)
    quiz = db.session.query(Assessment).filter_by(course_unit_id=1, type="test").one()
    # deadline: 2 days after the seed day, 17:00 EAT = 14:00 UTC
    assert quiz.deadline == datetime(2026, 11, 18, 14, 0)
    assert quiz.is_open(datetime(2026, 11, 16, 12, 0))


def test_question_keys_are_unique():
    keys = [q[0] for q in QUESTIONS]
    assert len(keys) == len(set(keys))


def test_login_page_renders_without_external_fonts(client):
    page = client.get("/login")
    assert page.status_code == 200
    assert "fonts.googleapis" not in page.get_data(as_text=True)


def test_stylesheet_and_fonts_are_served_locally(client):
    css = client.get("/static/css/paper.css")
    assert css.status_code == 200 and b"@import" not in css.data
    for f in ("caveat-400", "caveat-600", "caveat-700", "lora-400", "lora-600"):
        r = client.get(f"/static/fonts/{f}.woff2")
        assert r.status_code == 200 and r.data[:4] == b"wOF2"
        r.close()
    css.close()


def test_login_layout_uses_fluid_auth_classes(client):
    page = client.get("/login")
    css = client.get("/static/css/paper.css")
    assert b'class="auth-form"' in page.data
    assert b"inline-size: min(100%, 60ch)" not in css.data
    assert b"inline-size: min(100%, 480px)" in css.data


def test_seed_command_with_reset(app):
    runner = app.test_cli_runner()
    first = runner.invoke(args=["seed"])
    assert "Seeded: 22 users" in first.output
    again = runner.invoke(args=["seed"])
    assert again.exit_code != 0 and "already has data" in again.output
    reset = runner.invoke(args=["seed", "--reset"])
    assert reset.exit_code == 0 and "Seeded" in reset.output
