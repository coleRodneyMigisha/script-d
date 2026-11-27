"""CR-UI-08: the student Gradebook shows only their own marks, and only after release."""
from scriptd.models import CourseUnit

from .helpers import QUIZ, submit_directly
from .test_auth import STUDENT, login


def test_gradebook_needs_sign_in(client, seeded):
    r = client.get("/student/gradebook")
    assert r.status_code == 302 and r.headers["Location"].startswith("/login")


def test_lecturer_cannot_open_the_gradebook(client, seeded):
    login(client, "lecturer01", "lecturer-demo")
    assert client.get("/student/gradebook").status_code == 403


def test_unreleased_mark_is_hidden(client, seeded, db):
    a, sub = submit_directly(db, "student01")
    login(client, *STUDENT)
    html = client.get("/student/gradebook").get_data(as_text=True)
    assert "Awaiting release" in html
    assert f"{sub.total_marks} / {a.total_marks}" not in html
    assert f"/student/submissions/{sub.id}/result" not in html


def test_released_mark_and_link_are_shown(client, seeded, db):
    a, sub = submit_directly(db, "student01")
    a.results_released = True
    db.session.commit()
    login(client, *STUDENT)
    html = client.get("/student/gradebook").get_data(as_text=True)
    assert f"{sub.total_marks} / {a.total_marks}" in html
    assert f"/student/submissions/{sub.id}/result" in html


def test_only_my_own_submissions_appear(client, seeded, db):
    a, other = submit_directly(db, "student02")
    a.results_released = True
    db.session.commit()
    login(client, *STUDENT)
    html = client.get("/student/gradebook").get_data(as_text=True)
    assert f"/student/submissions/{other.id}/result" not in html
    assert "Not submitted" in html


def test_units_the_student_does_not_take_are_left_out(client, seeded):
    login(client, "student11", "student-demo")
    html = client.get("/student/gradebook").get_data(as_text=True)
    assert "Web basics check" not in html and QUIZ in html


def test_unit_filter_ignores_a_unit_that_is_not_mine(client, seeded):
    login(client, "student11", "student-demo")
    html = client.get("/student/gradebook?unit=2").get_data(as_text=True)
    assert "Web basics check" not in html


def test_empty_state_for_a_student_with_no_units(client, seeded, db):
    for unit in db.session.query(CourseUnit):
        unit.students = [s for s in unit.students if s.username != "student11"]
    db.session.commit()
    login(client, "student11", "student-demo")
    assert "not enrolled in any course unit" in client.get("/student/gradebook").get_data(as_text=True)
