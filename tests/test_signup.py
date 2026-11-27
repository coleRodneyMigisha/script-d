"""CR-05: sign up with a registration number from the pre-loaded list (US-01 as changed by CR-05)."""
import pytest

from scriptd.models import RegistrationNumber, User

from .test_auth import LECTURER, STUDENT, login, logout, token

GENERIC = "That registration number cannot be used to sign up."
STUDENT_NO, STAFF_NO = "S24B23/006", "STAFF/014"  # in the seed list, unclaimed


def signup(client, number, name="New Person", password="long-enough-pw", confirm=None):
    return client.post("/signup", data={
        "reg_no": number, "display_name": name, "password": password,
        "confirm": password if confirm is None else confirm, "_csrf": token(client, "/signup")})


def test_signup_page_is_public_and_login_page_links_to_it(client, seeded):
    assert client.get("/signup").status_code == 200
    assert 'href="/signup"' in client.get("/login").get_data(as_text=True)


def test_signed_in_user_visiting_signup_goes_home(client, seeded):
    login(client, *STUDENT)
    r = client.get("/signup")
    assert r.status_code == 302 and r.headers["Location"] == "/units"


def test_valid_student_signup_enrols_listed_units_and_signs_in(client, seeded, db):
    r = signup(client, STUDENT_NO, name="Amina K")
    assert r.status_code == 302 and r.headers["Location"] == "/units"
    user = db.session.query(User).filter_by(username=STUDENT_NO).one()
    assert user.role == "student" and user.display_name == "Amina K"
    assert sorted(u.code for u in db.session.query(RegistrationNumber).filter_by(number=STUDENT_NO).one().units) \
        == sorted(c for c in ("CSC2101", "CSC2205"))
    html = client.get("/units").get_data(as_text=True)
    own_units = html.split('<section class="landing-section" aria-labelledby="your-units-title">', 1)[1].split("</section>", 1)[0]
    assert "CSC2101" in own_units and "CSC2205" in own_units


def test_valid_staff_signup_starts_with_no_units(client, seeded, db):
    r = signup(client, STAFF_NO)
    assert r.status_code == 302 and r.headers["Location"] == "/units"
    user = db.session.query(User).filter_by(username=STAFF_NO).one()
    assert user.role == "lecturer"
    assert "Join a course unit" in client.get("/units").get_data(as_text=True)


def test_username_is_the_normalised_number_and_can_sign_in_again(client, seeded, db):
    signup(client, "  s24b23/006 ", password="long-enough-pw")
    assert db.session.query(User).filter_by(username="S24B23/006").count() == 1
    logout(client)
    r = login(client, "S24B23/006", "long-enough-pw")
    assert r.status_code == 302 and r.headers["Location"] == "/student/"


def test_password_is_hashed(client, seeded, db):
    signup(client, STUDENT_NO, password="long-enough-pw")
    u = db.session.query(User).filter_by(username=STUDENT_NO).one()
    assert "long-enough" not in u.password_hash and u.check_password("long-enough-pw")


def test_claimed_number_is_marked_with_its_user(client, seeded, db):
    signup(client, STAFF_NO)
    row = db.session.query(RegistrationNumber).filter_by(number=STAFF_NO).one()
    assert row.claimed_by.username == STAFF_NO


@pytest.mark.parametrize("bad", ["", "hello", "X24B23/006", "S24B23/06", "S24B2/006", "S24B23006", "STAFF/14",
                                 "STAFF/0145", "S24B23/006 extra", "STAFF-014"])
def test_bad_format_is_rejected(client, seeded, db, bad):
    before = db.session.query(User).count()
    r = signup(client, bad)
    assert r.status_code == 400 and "registration number" in r.get_data(as_text=True)
    assert db.session.query(User).count() == before


@pytest.mark.parametrize("number", ["S24B23/999", "STAFF/999", "J20D11/001"])
def test_number_not_on_the_list_is_rejected_with_the_generic_message(client, seeded, db, number):
    before = db.session.query(User).count()
    r = signup(client, number)
    assert r.status_code == 400 and GENERIC in r.get_data(as_text=True)
    assert db.session.query(User).count() == before


def test_already_claimed_number_gets_the_same_message_as_an_unknown_one(client, seeded, db):
    signup(client, STUDENT_NO)
    logout(client)
    claimed = signup(client, STUDENT_NO)
    unknown = signup(client, "S24B23/999")
    assert claimed.status_code == unknown.status_code == 400
    assert GENERIC in claimed.get_data(as_text=True) and GENERIC in unknown.get_data(as_text=True)
    assert db.session.query(User).filter_by(username=STUDENT_NO).count() == 1


def test_format_and_listed_role_must_agree(client, seeded, db):
    """A student-format number stored as lecturer (or the reverse) is refused: nobody can claim a role by format."""
    db.session.add_all([RegistrationNumber(number="S24B23/777", role="lecturer"),
                        RegistrationNumber(number="STAFF/777", role="student")])
    db.session.commit()
    for number in ("S24B23/777", "STAFF/777"):
        r = signup(client, number)
        assert r.status_code == 400 and GENERIC in r.get_data(as_text=True)
        assert db.session.query(User).filter_by(username=number).count() == 0
        assert db.session.query(RegistrationNumber).filter_by(number=number).one().claimed_by is None


def test_password_mismatch_is_rejected_and_number_stays_free(client, seeded, db):
    r = signup(client, STUDENT_NO, confirm="different-pw-1")
    assert r.status_code == 400 and "do not match" in r.get_data(as_text=True)
    assert db.session.query(User).filter_by(username=STUDENT_NO).count() == 0
    assert signup(client, STUDENT_NO).status_code == 302


def test_short_password_is_rejected(client, seeded, db):
    r = signup(client, STUDENT_NO, password="short7!")
    assert r.status_code == 400 and "at least 8 characters" in r.get_data(as_text=True)
    assert db.session.query(User).filter_by(username=STUDENT_NO).count() == 0


@pytest.mark.parametrize("name", ["", "   ", "x" * 101])
def test_display_name_is_required_and_limited(client, seeded, db, name):
    r = signup(client, STUDENT_NO, name=name)
    assert r.status_code == 400 and "name" in r.get_data(as_text=True).lower()
    assert db.session.query(User).filter_by(username=STUDENT_NO).count() == 0


def test_error_re_render_keeps_what_was_typed_but_never_the_password(client, seeded):
    html = signup(client, STUDENT_NO, name="Amina K", password="short").get_data(as_text=True)
    assert 'value="Amina K"' in html and 'value="short"' not in html


def test_signup_needs_a_csrf_token(client, seeded, db):
    r = client.post("/signup", data={"reg_no": STUDENT_NO, "display_name": "X", "password": "long-enough-pw",
                                     "confirm": "long-enough-pw"})
    assert r.status_code == 400 and db.session.query(User).filter_by(username=STUDENT_NO).count() == 0


def test_signup_does_not_let_a_signed_in_user_claim_a_number(client, seeded, db):
    login(client, *STUDENT)
    r = client.post("/signup", data={"reg_no": STAFF_NO, "display_name": "X", "password": "long-enough-pw",
                                     "confirm": "long-enough-pw", "_csrf": token(client, "/student/")})
    assert r.status_code == 302 and db.session.query(User).filter_by(username=STAFF_NO).count() == 0


def test_new_student_cannot_open_lecturer_pages_and_new_lecturer_cannot_open_student_pages(client, seeded):
    signup(client, STUDENT_NO)
    assert client.get("/lecturer/").status_code == 403
    logout(client)
    signup(client, STAFF_NO)
    assert client.get("/student/").status_code == 403


@pytest.mark.parametrize("who, home", [(LECTURER, "/units"), (STUDENT, "/units"),
                                       (("lecturer02", "lecturer-demo"), "/units")])
def test_seeded_logins_still_work(client, seeded, who, home):
    r = login(client, *who)
    assert r.status_code == 302 and r.headers["Location"] == home


def test_seed_list_is_synthetic_unclaimed_and_agrees_with_formats(db, seeded):
    import re
    rows = db.session.query(RegistrationNumber).all()
    assert len([r for r in rows if r.role == "student"]) >= 5 and len([r for r in rows if r.role == "lecturer"]) == 2
    assert len({r.number[3:6] for r in rows if r.role == "student"}) >= 2  # several programme codes
    for r in rows:
        assert r.claimed_by is None
        if r.role == "student":
            assert re.fullmatch(r"[SJM]\d{2}[A-Z]\d{2}/\d{3}", r.number) and r.units
        else:
            assert re.fullmatch(r"STAFF/\d{3}", r.number) and not r.units
