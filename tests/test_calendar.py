"""CR-UI-09: the student Calendar is derived from the student's own units; nothing else is stored."""
from datetime import timedelta

from scriptd.models import Assessment, CourseUnit, utcnow

from .test_auth import STUDENT, login
from .helpers import QUIZ, submit_directly


def add_assessment(db, unit_code, title, opens, closes):
    unit = db.session.query(CourseUnit).filter_by(code=unit_code).one()
    a = Assessment(course_unit_id=unit.id, created_by=1, type="test", title=title, status="published",
                   opens_at=opens, deadline=closes)
    db.session.add(a)
    db.session.commit()
    return a


def entry(html, title):
    return html.split(title)[1].split("</li>")[0]


def test_calendar_needs_sign_in(client, seeded):
    r = client.get("/student/calendar")
    assert r.status_code == 302 and r.headers["Location"].startswith("/login")


def test_lecturer_cannot_open_the_calendar(client, seeded):
    login(client, "lecturer01", "lecturer-demo")
    assert client.get("/student/calendar").status_code == 403


def test_states_upcoming_open_closed_submitted(client, seeded, db):
    now = utcnow()
    add_assessment(db, "CSC2101", "Future test", now + timedelta(days=2), now + timedelta(days=3))
    add_assessment(db, "CSC2101", "Old test", now - timedelta(days=5), now - timedelta(days=4))
    submit_directly(db, "student01")
    login(client, *STUDENT)
    html = client.get("/student/calendar").get_data(as_text=True)
    assert "Upcoming" in entry(html, "Future test")
    assert "Closed" in entry(html, "Old test")
    assert "Submitted" in entry(html, QUIZ)
    assert "Open" in entry(html, "Assignment 1: ER design")


def test_other_units_and_drafts_are_excluded(client, seeded):
    login(client, "student11", "student-demo")
    html = client.get("/student/calendar").get_data(as_text=True)
    assert "Web basics check" not in html and "Mid-semester exam" not in html


def test_items_are_in_opening_order(client, seeded, db):
    now = utcnow()
    add_assessment(db, "CSC2101", "Earliest", now - timedelta(days=30), now + timedelta(days=30))
    login(client, *STUDENT)
    html = client.get("/student/calendar").get_data(as_text=True)
    assert html.index("Earliest") < html.index(QUIZ)


def test_boundaries_are_inclusive(client, seeded, db):
    now = utcnow()
    a = add_assessment(db, "CSC2101", "Edge test", now, now + timedelta(hours=1))
    assert a.is_open(a.opens_at) and a.is_open(a.deadline) and not a.is_open(a.deadline + timedelta(seconds=1))


def test_an_assessment_spanning_midnight_shows_both_dates(client, seeded, db):
    now = utcnow().replace(hour=21, minute=0, second=0, microsecond=0)
    add_assessment(db, "CSC2101", "Midnight test", now - timedelta(hours=1), now + timedelta(hours=5))
    login(client, *STUDENT)
    text = entry(client.get("/student/calendar").get_data(as_text=True), "Midnight test")
    assert "Opens" in text and "Closes" in text
