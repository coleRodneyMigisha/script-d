"""CR-04: lecturers add and join course units."""
import pytest

from scriptd.models import CourseUnit, User

from .test_auth import LECTURER, STUDENT, choose_unit, login, token

LECTURER_2 = ("lecturer02", "lecturer-demo")
WEB = "CSC2205"


def add(client, code="CSC3100", name="Operating Systems", csrf=True):
    data = {"code": code, "name": name}
    if csrf:
        data["_csrf"] = token(client, "/lecturer/")
    return client.post("/lecturer/units/add", data=data)


def join(client, unit_id, csrf=True):
    data = {"unit_id": unit_id}
    if csrf:
        data["_csrf"] = token(client, "/lecturer/")
    return client.post("/lecturer/units/join", data=data)


def unit(db, code):
    return db.session.query(CourseUnit).filter(CourseUnit.code == code).one()


def teaches(db, username):
    return sorted(u.code for u in db.session.query(CourseUnit)
                  if username in [l.username for l in u.lecturers])


def test_course_units_page_shows_management_forms(client, seeded):
    login(client, *LECTURER_2)
    html = client.get("/lecturer/units").get_data(as_text=True)
    assert "Create a new course unit" in html and "Join an existing course unit" in html
    assert "CSC2205" in html


def test_dashboard_shows_the_selected_unit_workspace_without_management_forms(client, seeded):
    login(client, *LECTURER_2)
    html = client.get("/lecturer/").get_data(as_text=True)
    assert "CSC2101 · Introduction to Databases" in html
    assert "Published assessments" in html and "Enrolled students" in html
    assert "Pending release of results" in html
    assert "Topics" in html and "Question bank" in html and "Assessments" in html and "Results" in html
    assert "Create a new course unit" not in html and "Join an existing course unit" not in html


# ---------------------------------------------------------------- add
def test_add_unit_succeeds_and_creator_teaches_it(client, seeded, db):
    login(client, *LECTURER_2)
    r = add(client)
    assert r.status_code == 302 and r.headers["Location"] == "/lecturer/"
    u = unit(db, "CSC3100")
    assert u.name == "Operating Systems" and [l.username for l in u.lecturers] == ["lecturer02"]
    home = client.get("/lecturer/").get_data(as_text=True)
    assert "CSC3100" in home and "Operating Systems" in home


def test_add_unit_trims_spaces(client, seeded, db):
    login(client, *LECTURER_2)
    add(client, code="  CSC3100  ", name="  Operating   Systems ")
    u = unit(db, "CSC3100")
    assert u.name == "Operating Systems"


@pytest.mark.parametrize("code", ["CSC2101", "csc2101", " Csc2101 "])
def test_duplicate_code_is_refused_case_insensitively(client, seeded, db, code):
    login(client, *LECTURER_2)
    before = db.session.query(CourseUnit).count()
    r = add(client, code=code)
    assert r.status_code == 400 and "already exists" in r.get_data(as_text=True)
    assert db.session.query(CourseUnit).count() == before


@pytest.mark.parametrize("code, name", [("", "Name"), ("CODE1", ""), ("   ", "Name"), ("CODE1", "   "), ("", "")])
def test_missing_fields_are_refused_and_the_form_keeps_the_input(client, seeded, db, code, name):
    login(client, *LECTURER_2)
    before = db.session.query(CourseUnit).count()
    r = add(client, code=code, name=name)
    assert r.status_code == 400 and 'role="alert"' in r.get_data(as_text=True)
    assert db.session.query(CourseUnit).count() == before
    if name.strip():
        assert f'value="{name}"' in r.get_data(as_text=True)


def test_too_long_fields_are_refused(client, seeded, db):
    login(client, *LECTURER_2)
    assert add(client, code="C" * 21).status_code == 400
    assert add(client, name="N" * 101).status_code == 400


def test_add_unit_needs_csrf(client, seeded, db):
    login(client, *LECTURER_2)
    assert add(client, csrf=False).status_code == 400
    assert db.session.query(CourseUnit).filter_by(code="CSC3100").count() == 0


def test_student_cannot_add_a_unit(client, seeded, db):
    login(client, *STUDENT)
    r = client.post("/lecturer/units/add", data={"code": "X1", "name": "X", "_csrf": token(client, "/student/")})
    assert r.status_code == 403 and db.session.query(CourseUnit).filter_by(code="X1").count() == 0


def test_anonymous_cannot_add_a_unit(client, seeded):
    r = client.post("/lecturer/units/add", data={"code": "X1", "name": "X"})
    assert r.status_code == 400  # no CSRF token without a session


# ---------------------------------------------------------------- join
def test_join_unit_succeeds(client, seeded, db):
    login(client, *LECTURER_2)
    r = join(client, unit(db, WEB).id)
    assert r.status_code == 302 and r.headers["Location"] == "/units"
    assert teaches(db, "lecturer02") == ["CSC2101", WEB]
    assert "There is no other course unit to join." in client.get("/lecturer/units").get_data(as_text=True)


def test_double_join_is_refused(client, seeded, db):
    login(client, *LECTURER_2)
    uid = unit(db, "CSC2101").id  # already teaches it
    r = join(client, uid)
    assert r.status_code == 400 and "already" in r.get_data(as_text=True)
    assert teaches(db, "lecturer02") == ["CSC2101"]
    join(client, unit(db, WEB).id)
    assert join(client, unit(db, WEB).id).status_code == 400
    assert teaches(db, "lecturer02") == ["CSC2101", WEB]


@pytest.mark.parametrize("value", ["99999", "abc", ""])
def test_unknown_unit_is_refused(client, seeded, db, value):
    login(client, *LECTURER_2)
    r = join(client, value)
    assert r.status_code == 400 and 'role="alert"' in r.get_data(as_text=True)


def test_join_needs_csrf(client, seeded, db):
    login(client, *LECTURER_2)
    assert join(client, unit(db, WEB).id, csrf=False).status_code == 400
    assert teaches(db, "lecturer02") == ["CSC2101"]


def test_student_cannot_join_a_unit(client, seeded, db):
    login(client, *STUDENT)
    r = client.post("/lecturer/units/join", data={"unit_id": unit(db, WEB).id, "_csrf": token(client, "/student/")})
    assert r.status_code == 403


def test_joined_lecturer_can_see_and_set_for_that_unit(client, seeded, db):
    login(client, *LECTURER_2)
    join(client, unit(db, WEB).id)
    assert choose_unit(client, WEB).status_code == 302
    html = client.get("/lecturer/assessments").get_data(as_text=True)
    assert "Setting for <b>CSC2205" in html and "Web basics check" in html


def test_lecturer_who_added_a_unit_can_set_for_it_and_start_empty(client, seeded, db):
    login(client, *LECTURER_2)
    add(client)
    assert choose_unit(client, "CSC3100").status_code == 302
    html = client.get("/lecturer/topics").get_data(as_text=True)
    assert "Setting for <b>CSC3100" in html


def test_joining_does_not_change_other_lecturers(client, seeded, db):
    login(client, *LECTURER_2)
    join(client, unit(db, WEB).id)
    assert teaches(db, "lecturer01") == ["CSC2101", WEB]
