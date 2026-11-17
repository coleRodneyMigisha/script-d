"""T16: course content, topics covered per week (US-03)."""
import re

import pytest

from scriptd.models import Question, Topic

from .test_auth import LECTURER, STUDENT, choose_unit, login, token


@pytest.fixture
def lecturer(client, seeded):
    login(client, *LECTURER)
    choose_unit(client)
    return client


def post(client, url, **data):
    return client.post(url, data={**data, "_csrf": token(client, "/lecturer/topics")})


def test_topics_listed_by_week(lecturer):
    """US-03 AC2."""
    html = lecturer.get("/lecturer/topics").get_data(as_text=True)
    weeks = [int(w) for w in re.findall(r"<h2>Week (\d+)</h2>", html)]
    assert weeks == sorted(weeks) == [1, 2, 3, 4, 5, 6]
    assert "SQL: SELECT, WHERE, ORDER BY" in html


def test_usage_count_shown(lecturer, db):
    html = lecturer.get("/lecturer/topics").get_data(as_text=True)
    week3 = db.session.query(Topic).filter_by(course_unit_id=1, week=3).one()
    n = db.session.query(Question).filter_by(topic_id=week3.id).count()
    assert f"(used by {n} questions)" in html


def test_add_topic(lecturer, db):
    """US-03 AC1."""
    r = post(lecturer, "/lecturer/topics", week="7", title="  Indexes   and query plans ")
    assert r.status_code == 302
    t = db.session.query(Topic).filter_by(course_unit_id=1, week=7).one()
    assert t.title == "Indexes and query plans"
    assert "Added to week 7" in lecturer.get("/lecturer/topics").get_data(as_text=True)


@pytest.mark.parametrize("week, title, field, message", [
    ("0", "x", "week", "Choose a week from 1 to 15."),
    ("16", "x", "week", "Choose a week from 1 to 15."),
    ("three", "x", "week", "Choose a week from 1 to 15."),
    ("", "x", "week", "Choose a week from 1 to 15."),
    ("4", "   ", "title", "Write the topic."),
    ("4", "x" * 101, "title", "Keep the topic to 100 characters"),
])
def test_invalid_topic_is_refused_with_a_message_by_the_field(lecturer, db, week, title, field, message):
    """US-03 AC1 limits; US-14 AC1 error next to the field."""
    before = db.session.query(Topic).count()
    r = post(lecturer, "/lecturer/topics", week=week, title=title)
    html = r.get_data(as_text=True)
    assert r.status_code == 400 and message in html and f'id="{field}-error"' in html
    assert db.session.query(Topic).count() == before


def test_title_of_exactly_100_characters_is_accepted(lecturer, db):
    assert post(lecturer, "/lecturer/topics", week="8", title="y" * 100).status_code == 302


def test_edit_topic(lecturer, db):
    t = db.session.query(Topic).filter_by(course_unit_id=1, week=6).one()
    page = lecturer.get(f"/lecturer/topics?edit={t.id}").get_data(as_text=True)
    assert "Edit topic" in page and t.title in page
    r = post(lecturer, f"/lecturer/topics/{t.id}", week="9", title="Transactions, locking and recovery")
    assert r.status_code == 302
    db.session.expire_all()
    t = db.session.get(Topic, t.id)
    assert (t.week, t.title) == (9, "Transactions, locking and recovery")


def test_edit_with_errors_keeps_the_edit_form(lecturer, db):
    t = db.session.query(Topic).filter_by(course_unit_id=1, week=6).one()
    r = post(lecturer, f"/lecturer/topics/{t.id}", week="99", title="x")
    assert r.status_code == 400 and "Edit topic" in r.get_data(as_text=True)


def test_delete_unused_topic(lecturer, db):
    post(lecturer, "/lecturer/topics", week="10", title="Spare topic")
    t = db.session.query(Topic).filter_by(title="Spare topic").one()
    r = post(lecturer, f"/lecturer/topics/{t.id}/delete")
    assert r.status_code == 302
    assert db.session.query(Topic).filter_by(title="Spare topic").count() == 0


def test_delete_topic_in_use_is_refused_with_a_reason(lecturer, db):
    """US-03 AC3."""
    t = db.session.query(Topic).filter_by(course_unit_id=1, week=3).one()
    r = post(lecturer, f"/lecturer/topics/{t.id}/delete")
    assert r.status_code == 302
    html = lecturer.get("/lecturer/topics").get_data(as_text=True)
    assert "cannot be deleted" in html and "4 questions" in html
    assert db.session.get(Topic, t.id) is not None


def test_unknown_topic_is_404(lecturer):
    assert lecturer.get("/lecturer/topics?edit=9999").status_code == 404
    assert post(lecturer, "/lecturer/topics/9999/delete").status_code == 404


def test_students_cannot_change_topics(client, seeded, db):
    login(client, *STUDENT)
    t = db.session.query(Topic).first()
    tok = token(client, "/student/")
    for url in ("/lecturer/topics", f"/lecturer/topics/{t.id}", f"/lecturer/topics/{t.id}/delete"):
        assert client.post(url, data={"week": "1", "title": "x", "_csrf": tok}).status_code == 403
