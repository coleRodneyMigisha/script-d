"""T32: the access-control matrix (PLAN 8.2: "student cannot open guide, others' results or lecturer pages: 0 failures").

Every route in app.url_map must have a row in EXPECTED. A new route with no row fails test_every_route_has_a_row, so
nobody can add a page and forget to decide who may open it. Each row says what each of six visitors gets.

The subject is the web unit (CSC2205), because it separates every role cleanly:
  anon       nobody signed in
  s_in       student01: takes the unit and owns the submission used in the URLs
  s_other    student02: takes the unit, owns no submission
  s_out      student15: does not take the unit
  l_owner    lecturer01: teaches the unit and wrote its assessment
  l_other    lecturer02: teaches only the databases unit, so the web unit is not theirs
Outcomes: LOGIN = redirect to /login, 403, 404, 405, or OK = the request was allowed through (200, a redirect that is
not to /login, or 400 from the form's own validation; whatever the form did, access was not refused).
"""
import re

import pytest
from flask import current_app, g

from scriptd.models import Answer, Assessment, GuideEntry, Submission, Topic, User

from .test_auth import LECTURER, STUDENT, choose_unit, login, token

LOGIN, OK = "login", "ok"
ROLES = ["anon", "s_in", "s_other", "s_out", "l_owner", "l_other"]
USERS = {"s_in": ("student01", "student-demo"), "s_other": ("student02", "student-demo"),
         "s_out": ("student15", "student-demo"), "l_owner": LECTURER, "l_other": ("lecturer02", "lecturer-demo")}
WEB = "Web basics check"


def row(anon, s_in, s_other, s_out, l_owner, l_other):
    return dict(zip(ROLES, (anon, s_in, s_other, s_out, l_owner, l_other)))


PUBLIC = row(OK, OK, OK, OK, OK, OK)                          # login, sign-up
ANY_USER = row(LOGIN, OK, OK, OK, OK, OK)                     # index, logout
LECTURER_OWN_UNIT = row(LOGIN, 403, 403, 403, OK, OK)         # pages that show the lecturer's own unit, whatever it is
LECTURER_ID = row(LOGIN, 403, 403, 403, OK, 404)              # pages addressed by an id inside the web unit
STUDENT_HOME = row(LOGIN, OK, OK, OK, 403, 403)
STUDENT_UNIT = row(LOGIN, OK, OK, 404, 403, 403)              # needs to take the unit
STUDENT_OWN = row(LOGIN, OK, 404, 404, 403, 403)              # needs to own the submission

EXPECTED = {
    "auth.login": PUBLIC, "auth.signup": PUBLIC, "auth.logout": row(LOGIN, LOGIN, LOGIN, LOGIN, LOGIN, LOGIN), "main.index": ANY_USER,
    "main.unit_landing": ANY_USER, "student.enroll_unit": row(LOGIN, OK, OK, OK, 403, 403),
    "lecturer.home": LECTURER_OWN_UNIT, "lecturer.results_index": LECTURER_OWN_UNIT, "lecturer.units": LECTURER_OWN_UNIT, "lecturer.topics": LECTURER_OWN_UNIT, "lecturer.questions": LECTURER_OWN_UNIT,
    "lecturer.assessments": LECTURER_OWN_UNIT, "lecturer.new_assessment": LECTURER_OWN_UNIT,
    "lecturer.add_topic": LECTURER_OWN_UNIT, "lecturer.add_question": LECTURER_OWN_UNIT,
    "lecturer.create_assessment": LECTURER_OWN_UNIT, "lecturer.add_unit": LECTURER_OWN_UNIT,
    "lecturer.join_unit": LECTURER_OWN_UNIT, "lecturer.choose_unit": LECTURER_OWN_UNIT,
    "lecturer.edit_topic": LECTURER_ID, "lecturer.delete_topic": LECTURER_ID,
    "lecturer.view_assessment": LECTURER_ID, "lecturer.update_assessment": LECTURER_ID,
    "lecturer.view_guide": LECTURER_ID, "lecturer.correct_guide_entry": LECTURER_ID,
    "lecturer.results": LECTURER_ID, "lecturer.results_csv": LECTURER_ID, "lecturer.release": LECTURER_ID,
    "lecturer.script": LECTURER_ID, "lecturer.override_answer": LECTURER_ID,
    "student.home": STUDENT_HOME, "student.gradebook": STUDENT_HOME, "student.calendar": STUDENT_HOME, "student.unit_page": STUDENT_UNIT, "student.assessment_page": STUDENT_UNIT,
    "student.submit_assessment": STUDENT_UNIT,
    "student.submission_confirmation": STUDENT_OWN, "student.my_result": STUDENT_OWN,
}
LOGOUT_LAST = ["auth.logout"]  # signing out ends the session, so it is tried last


def rules():
    from flask import current_app, g
    return [r for r in current_app.url_map.iter_rules() if r.endpoint != "static"]


def test_every_route_has_a_row(app):
    """The guard: adding a route without deciding who may open it fails here."""
    assert {r.endpoint for r in rules()} == set(EXPECTED)


def test_every_row_names_every_role():
    assert all(set(r) == set(ROLES) for r in EXPECTED.values())


@pytest.fixture
def world(seeded, db):
    """Ids from the web unit, plus a submission by student01 with one answer."""
    a = db.session.query(Assessment).filter_by(title=WEB).one()
    student = db.session.query(User).filter_by(username="student01").one()
    sub = Submission(assessment=a, student=student, answers=[Answer(question=q, response="x", auto_marks=0)
                                                            for q in a.questions])
    db.session.add(sub)
    db.session.commit()
    return {"assessment_id": a.id, "unit_id": a.course_unit_id, "topic_id": a.topics[0].id,
            "entry_id": a.guide.entries[0].id, "submission_id": sub.id, "answer_id": sub.answers[0].id}


def build(endpoint, ids):
    rule = next(r for r in rules() if r.endpoint == endpoint)
    values = {"assessment_id": ids["assessment_id"], "unit_id": ids["unit_id"], "topic_id": ids["topic_id"],
              "entry_id": ids["entry_id"], "submission_id": ids["submission_id"], "answer_id": ids["answer_id"]}
    method = "POST" if "POST" in rule.methods and "GET" not in rule.methods else "GET"
    adapter = current_app.url_map.bind("localhost")
    return method, adapter.build(endpoint, {k: v for k, v in values.items() if k in rule.arguments})


FORM = {"marks": "1", "reason": "x", "unit_id": "", "code": "", "name": "", "title": "", "week": "", "body": "",
        "correct_answer": "x", "tolerance": ""}


def visit(client, role, endpoint, ids):
    method, path = build(endpoint, ids)
    if method == "GET":
        return client.get(path)
    home = "/login" if role == "anon" else ("/student/" if role.startswith("s_") else "/lecturer/")
    return client.post(path, data={**FORM, "_csrf": token(client, home)})


def judge(response, expected):
    where = response.headers.get("Location", "")
    if expected == LOGIN:
        return response.status_code == 302 and where.startswith("/login")
    if expected == OK:
        return response.status_code in (200, 302, 400) and not where.startswith("/login")
    return response.status_code == expected


def client_as(app, role):
    """A fresh browser. The shared app context in conftest keeps flask.g between requests, so the cached
    current_user of an earlier client would leak into this one; open() forgets it before every request."""
    c = app.test_client()
    real_open = c.open

    def open_forgetting_user(*args, **kwargs):
        for name in ("_login_user", "unit", "units"):
            g.pop(name, None)
        return real_open(*args, **kwargs)

    c.open = open_forgetting_user
    if role != "anon":
        assert login(c, *USERS[role]).status_code == 302
        if role == "l_owner":
            choose_unit(c, "CSC2205")
    return c


@pytest.mark.parametrize("role", ROLES)
def test_matrix_for_role(app, world, role):
    failures = []
    client = client_as(app, role)
    for endpoint in sorted(EXPECTED, key=lambda e: e in LOGOUT_LAST):
        response = visit(client, role, endpoint, world)
        if not judge(response, EXPECTED[endpoint][role]):
            failures.append(f"{role} {endpoint}: expected {EXPECTED[endpoint][role]}, got {response.status_code} "
                            f"{response.headers.get('Location', '')}")
    assert not failures, "\n".join(failures)


# ---------------------------------------------------------------- what the matrix cannot show by status alone
def test_outsiders_never_receive_the_guide_or_scripts_in_the_body(app, world):
    """Not only the status: a refused page must not carry the data either."""
    for role in ("anon", "s_in", "s_other", "s_out", "l_other"):
        c = client_as(app, role)
        for endpoint in ("lecturer.view_guide", "lecturer.results", "lecturer.script", "lecturer.results_csv"):
            body = visit(c, role, endpoint, world).get_data(as_text=True)
            body = re.sub(r"<aside class=\"sidebar\".*?</aside>", "", body,
                          flags=re.S)  # a visitor may see their own name there
            assert "student01" not in body and "Which protocol carries web pages" not in body, (role, endpoint)


def test_lecturer_pages_of_the_other_unit_do_not_list_its_rows(app, world):
    c = client_as(app, "l_other")  # teaches databases only
    for path in ("/lecturer/assessments", "/lecturer/topics", "/lecturer/questions", "/lecturer/"):
        body = c.get(path).get_data(as_text=True)
        assert WEB not in body and "How the web works" not in body and "Which protocol carries" not in body, path


def test_student_lists_show_only_own_units_and_published_work(app, world):
    body = client_as(app, "s_out").get("/student/").get_data(as_text=True)
    assert "CSC2205" not in body


def test_join_unit_is_the_only_way_in_and_it_opens_the_unit_up_cr04(app, world, db):
    """CR-04 by design: a lecturer who joins a unit gets its pages. Before joining: 404. After: 200."""
    c = client_as(app, "l_other")
    results = f"/lecturer/assessments/{world['assessment_id']}/results"
    assert c.get(results).status_code == 404
    unit_id = world["unit_id"]
    assert c.post("/lecturer/units/join", data={"unit_id": unit_id, "_csrf": token(c, "/lecturer/")}).status_code == 302
    c.post("/lecturer/unit", data={"unit_id": unit_id, "_csrf": token(c, "/lecturer/")})  # now choose it
    assert c.get(results).status_code == 200


def test_lecturer_cannot_switch_to_a_unit_they_do_not_teach(app, world):
    c = client_as(app, "l_other")
    r = c.post("/lecturer/unit", data={"unit_id": world["unit_id"], "_csrf": token(c, "/lecturer/")})
    assert r.status_code == 302 and r.headers["Location"] == "/lecturer/"
    assert c.get(f"/lecturer/assessments/{world['assessment_id']}/guide").status_code == 404


def test_joined_lecturer_still_cannot_change_a_colleagues_assessment(app, world, db):
    """handle_builder: a unit's lecturers share questions, but each changes only their own assessments."""
    c = client_as(app, "l_other")
    t = token(c, "/lecturer/")
    c.post("/lecturer/units/join", data={"unit_id": world["unit_id"], "_csrf": t})
    c.post("/lecturer/unit", data={"unit_id": world["unit_id"], "_csrf": t})
    r = c.post(f"/lecturer/assessments/{world['assessment_id']}", data={"_csrf": t, "title": "hijack"})
    assert r.status_code == 403


# ---------------------------------------------------------------- object-id tampering
def test_student_cannot_submit_into_another_assessment_with_swapped_ids(app, world, db):
    """A hidden q_ field of a question that is not in this assessment is refused, nothing is stored."""
    other = db.session.query(Assessment).filter(Assessment.id != world["assessment_id"]).first()
    foreign_question = other.questions[0].id
    c = client_as(app, "s_other")
    r = c.post(f"/student/assessments/{world['assessment_id']}/submit",
               data={f"q_{foreign_question}": "x", "_csrf": token(c, "/student/")})
    assert r.status_code == 400
    assert db.session.query(Submission).filter_by(student_id=db.session.query(User).filter_by(username="student02")
                                                  .one().id).count() == 0


def test_student_cannot_submit_to_an_assessment_of_a_unit_they_do_not_take(app, world, db):
    c = client_as(app, "s_out")
    r = c.post(f"/student/assessments/{world['assessment_id']}/submit", data={"_csrf": token(c, "/student/")})
    assert r.status_code == 404


def test_guide_entry_of_another_assessment_is_not_editable_through_this_one(app, world, db):
    """URL says assessment A, entry id belongs to assessment B (both in the lecturer's reach)."""
    other = db.session.query(Assessment).filter(Assessment.guide != None, Assessment.id != world["assessment_id"]).first()  # noqa: E711
    entry = other.guide.entries[0]
    c = client_as(app, "l_owner")
    mine = f"/lecturer/assessments/{world['assessment_id']}/guide/{entry.id}"
    assert c.post(mine, data={"_csrf": token(c, "/lecturer/"), "marks": "1", "correct_answer": "x"}).status_code == 404
    other_url = f"/lecturer/assessments/{other.id}/guide/{entry.id}"
    assert c.post(other_url, data={"_csrf": token(c, "/lecturer/"), "marks": "1"}).status_code == 404  # other unit


def test_lecturer_cannot_attach_another_units_topic_to_a_question_or_assessment(app, world, db):
    c = client_as(app, "l_owner")  # in the web unit
    foreign = db.session.query(Topic).filter(Topic.id != world["topic_id"], Topic.course_unit_id != world["unit_id"]).first()
    t = token(c, "/lecturer/")
    q = c.post("/lecturer/questions", data={"_csrf": t, "type": "true_false", "body": "Q", "topic": foreign.id,
                                            "marks": "1", "tf": "true"})
    assert q.status_code == 400
    a = c.post("/lecturer/assessments/new", data={"_csrf": t, "type": "test", "title": "T", "topics": foreign.id,
                                                  "opens": "2026-12-01T08:00", "deadline": "2026-12-02T08:00"})
    assert a.status_code == 400
    assert c.post(f"/lecturer/topics/{foreign.id}", data={"_csrf": t, "week": "1", "title": "x"}).status_code == 404
    assert c.get(f"/lecturer/topics?edit={foreign.id}").status_code == 404


@pytest.mark.parametrize("huge", ["99999999999999999999999", "0", "-1", "abc", "²", "٣"])
def test_odd_ids_in_urls_and_fields_are_404_or_400_never_500(app, world, huge):
    c = client_as(app, "l_owner")
    t = token(c, "/lecturer/")
    for path in (f"/lecturer/assessments/{huge}", f"/lecturer/submissions/{huge}", f"/lecturer/topics?edit={huge}"):
        assert c.get(path).status_code in (404,), path
    for path in (f"/lecturer/answers/{huge}/override", f"/lecturer/topics/{huge}/delete"):
        assert c.post(path, data={"_csrf": t, "marks": "1", "reason": "x"}).status_code == 404, path
    assert c.post("/lecturer/units/join", data={"_csrf": t, "unit_id": huge}).status_code == 400
    assert c.post("/lecturer/unit", data={"_csrf": t, "unit_id": huge}).status_code == 302
    s = client_as(app, "s_in")
    assert s.get(f"/student/units/{huge}").status_code == 404


# ---------------------------------------------------------------- methods and CSRF
def test_post_only_routes_reject_get(app, world):
    get_paths = {r.rule for r in rules() if "GET" in r.methods}  # /topics is GET and POST on two endpoints
    post_only = [r.endpoint for r in rules() if "POST" in r.methods and "GET" not in r.methods
                 and r.rule not in get_paths]
    assert post_only  # the list is derived, so a new POST-only route is covered at once
    for role in ("l_owner", "s_in"):
        c = client_as(app, role)
        for endpoint in post_only:
            method, path = build(endpoint, world)
            assert c.get(path).status_code == 405, (role, endpoint)


def test_every_post_without_a_valid_token_is_refused(app, world, db):
    post_routes = [r.endpoint for r in rules() if "POST" in r.methods]
    assert {"auth.login", "auth.signup", "auth.logout"} <= set(post_routes)
    for role in ROLES:
        c = client_as(app, role)
        for endpoint in post_routes:
            path = build(endpoint, world)[1]
            for data in ({}, {"_csrf": ""}, {"_csrf": "wrong"}, {"_csrf": "x" * 5000}):
                r = c.post(path, data={**FORM, **data})
                assert r.status_code == 400, (role, endpoint, data)
    # ... and a token from another session is no good either
    stolen = token(client_as(app, "s_other"), "/student/")
    c = client_as(app, "l_owner")
    assert c.post(f"/lecturer/assessments/{world['assessment_id']}/release", data={"_csrf": stolen}).status_code == 400
    db.session.expire_all()
    assert db.session.get(Assessment, world["assessment_id"]).results_released is False


def test_token_in_query_string_or_header_does_not_count(app, world):
    c = client_as(app, "l_owner")
    t = token(c, "/lecturer/")
    url = f"/lecturer/assessments/{world['assessment_id']}/release"
    assert c.post(url + f"?_csrf={t}").status_code == 400
    assert c.post(url, headers={"X-CSRF-Token": t}).status_code == 400


# ---------------------------------------------------------------- headers and cookies
def test_security_headers_on_every_kind_of_response(app, world):
    for role, path in (("anon", "/login"), ("anon", "/lecturer/"), ("s_in", "/student/"), ("s_in", "/lecturer/"),
                       ("l_owner", "/lecturer/"), ("l_owner", "/nope")):
        r = client_as(app, role).get(path)
        assert r.headers["X-Content-Type-Options"] == "nosniff", path
        assert r.headers["X-Frame-Options"] == "DENY", path
        assert "frame-ancestors 'none'" in r.headers["Content-Security-Policy"], path


def test_signed_in_pages_are_no_store(app, world):
    assert client_as(app, "s_in").get("/student/").headers["Cache-Control"] == "no-store"


def test_session_cookie_is_httponly_and_samesite_lax(app, world):
    r = app.test_client().get("/login")
    cookie = next(v for k, v in r.headers.items() if k == "Set-Cookie")
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert "Secure" not in cookie  # local HTTP must keep working


def test_oversized_request_body_is_refused(app, world):
    c = client_as(app, "s_in")
    r = c.post("/student/assessments/1/submit", data={"_csrf": token(c, "/student/"), "q_1": "x" * (2 * 1024 * 1024)})
    assert r.status_code == 413
