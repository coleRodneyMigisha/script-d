"""T15: sign-in (US-01) and role-based access (US-02)."""
import re

import pytest

from scriptd.models import User

LECTURER = ("lecturer01", "lecturer-demo")
STUDENT = ("student01", "student-demo")


def token(client, path="/login"):
    html = client.get(path).get_data(as_text=True)
    return re.search(r'name="_csrf" value="([^"]+)"', html).group(1)


def login(client, username, password, next_url=None):
    url = "/login" + (f"?next={next_url}" if next_url else "")
    return client.post(url, data={"username": username, "password": password, "_csrf": token(client)})


def choose_unit(client, code="CSC2101", home="/lecturer/"):
    """CR-03: a lecturer who teaches several units chooses the one they are setting for."""
    from scriptd.extensions import db
    from scriptd.models import CourseUnit
    unit = db.session.query(CourseUnit).filter_by(code=code).one()
    return client.post("/lecturer/unit", data={"unit_id": unit.id, "_csrf": token(client, home)})


def logout(client, home="/student/"):
    return client.post("/logout", data={"_csrf": token(client, home)})


def get_rules(app, prefix):
    """Every GET page without URL parameters under a prefix, so pages added later are covered too."""
    return sorted(r.rule for r in app.url_map.iter_rules()
                  if "GET" in r.methods and not r.arguments and r.rule.startswith(prefix) and r.endpoint != "static")


# ---------------------------------------------------------------- US-01 log in
@pytest.mark.parametrize("who, home", [(LECTURER, "/units"), (STUDENT, "/units")])
def test_valid_login_goes_to_the_role_home(client, seeded, who, home):
    """US-01 AC1."""
    r = login(client, *who)
    assert r.status_code == 302 and r.headers["Location"] == home
    page = client.get(home).get_data(as_text=True)
    assert "script" in page and "landing-unit" in page
    assert "sidebar" not in page


def test_wrong_password_and_unknown_user_get_the_same_answer(client, seeded):
    """US-01 AC2: never says which one was wrong."""
    bad_password = login(client, "student01", "nope")
    unknown_user = login(client, "nobody", "student-demo")
    assert bad_password.status_code == unknown_user.status_code == 401
    for r in (bad_password, unknown_user):
        html = r.get_data(as_text=True)
        assert "Invalid username or password." in html
        assert "Signed in as" not in html


def test_passwords_are_not_stored_in_plain_text(db, seeded):
    """US-01 AC3."""
    for u in db.session.query(User):
        assert "demo" not in u.password_hash and u.password_hash.startswith(("scrypt:", "pbkdf2:"))


def test_logout_ends_the_session(client, seeded):
    """US-01 AC4."""
    login(client, *STUDENT)
    r = logout(client)
    assert r.status_code == 302 and r.headers["Location"] == "/login"
    after = client.get("/student/")
    assert after.status_code == 302 and after.headers["Location"].startswith("/login")


def test_signed_in_pages_are_not_cached(client, seeded):
    """US-01 AC4: the back button after sign-out cannot show a cached page."""
    login(client, *LECTURER)
    assert client.get("/lecturer/").headers["Cache-Control"] == "no-store"


def test_logout_needs_post(client, seeded):
    login(client, *STUDENT)
    assert client.get("/logout").status_code == 405


def test_signed_in_user_visiting_login_goes_home(client, seeded):
    login(client, *STUDENT)
    r = client.get("/login")
    assert r.status_code == 302 and r.headers["Location"] == "/units"


# ---------------------------------------------------------------- US-02 role-based access
def test_every_page_needs_sign_in_except_login(app, client, seeded):
    """US-02 AC4, checked over every registered page."""
    rules = get_rules(app, "/")
    assert "/lecturer/" in rules and "/student/" in rules
    for rule in rules:
        r = client.get(rule)
        if rule in ("/login", "/signup"):
            assert r.status_code == 200
        else:
            assert r.status_code == 302 and r.headers["Location"].startswith("/login"), rule


def test_student_is_refused_every_lecturer_page(app, client, seeded):
    """US-02 AC1."""
    login(client, *STUDENT)
    for rule in get_rules(app, "/lecturer/"):
        assert client.get(rule).status_code == 403, rule


def test_lecturer_is_refused_every_student_page(app, client, seeded):
    login(client, *LECTURER)
    for rule in get_rules(app, "/student/"):
        assert client.get(rule).status_code == 403, rule


def test_next_returns_to_the_requested_page(client, seeded):
    r = client.get("/lecturer/")
    assert r.headers["Location"] == "/login?next=/lecturer/"
    r = login(client, *LECTURER, next_url="/lecturer/")
    assert r.headers["Location"] == "/lecturer/"


@pytest.mark.parametrize("evil", ["https://evil.example/", "//evil.example/", "javascript:alert(1)"])
def test_next_cannot_leave_the_site(client, seeded, evil):
    r = login(client, *STUDENT, next_url=evil)
    assert r.headers["Location"] == "/student/"


# ---------------------------------------------------------------- form safety
def test_post_without_csrf_token_is_refused(client, seeded):
    r = client.post("/login", data={"username": "student01", "password": "student-demo"})
    assert r.status_code == 400


def test_post_with_wrong_csrf_token_is_refused(client, seeded):
    token(client)
    r = client.post("/login", data={"username": "student01", "password": "student-demo", "_csrf": "forged"})
    assert r.status_code == 400
