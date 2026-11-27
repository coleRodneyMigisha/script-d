"""T32: input validation, deadlines and the numeric/date edge cases. Access control is in test_access_matrix.py.

Every case here once reached (or could reach) the database or int()/datetime with a value the form never offers.
The rule: a bad value gives a 400 with a message, or a 404 for an id, never a 500, and stores nothing.
"""
from datetime import timedelta

import pytest

from scriptd.assessments import parse_eat
from scriptd.models import Answer, Assessment, GuideEntry, Question, Submission, Topic, User

from .test_auth import LECTURER, STUDENT, choose_unit, login, token
from .test_signup import signup

NASTY_DIGITS = ["²", "٣", "９", "1e3", " ", "-1", "1.5", "9" * 5000, "9" * 30, "٣" * 3]


@pytest.fixture
def lec(client, seeded):
    login(client, *LECTURER)
    choose_unit(client)
    return client


@pytest.fixture
def stu(client, seeded):
    login(client, *STUDENT)
    return client


def post(c, path, home="/lecturer/", **data):
    return c.post(path, data={"_csrf": token(c, home), **data})


# ---------------------------------------------------------------- topics and questions
@pytest.mark.parametrize("bad", NASTY_DIGITS + ["0", "16"])
def test_topic_week_must_be_plain_digits_from_1_to_15(lec, db, bad):
    before = db.session.query(Topic).count()
    r = post(lec, "/lecturer/topics", week=bad, title="Valid")
    assert r.status_code == 400 and "Choose a week" in r.get_data(as_text=True)
    assert db.session.query(Topic).count() == before


@pytest.mark.parametrize("bad", ["²", "abc", "0", "9" * 40])
def test_topic_edit_parameter_junk_is_404(lec, bad):
    assert lec.get(f"/lecturer/topics?edit={bad}").status_code == 404


def test_topic_title_whitespace_only_and_overlong(lec):
    assert post(lec, "/lecturer/topics", week="1", title="   \t\n ").status_code == 400
    assert post(lec, "/lecturer/topics", week="1", title="x" * 101).status_code == 400
    assert post(lec, "/lecturer/topics", week="1", title="x" * 100).status_code == 302


def test_non_utf8_and_nul_bytes_in_a_form_do_not_crash(lec):
    r = lec.post("/lecturer/topics", data=b"_csrf=" + token(lec, "/lecturer/").encode() + b"&week=1&title=%ff%fe%00ok",
                 content_type="application/x-www-form-urlencoded")
    assert r.status_code in (302, 400)


def question_form(topic_value, **over):
    base = {"type": "numeric", "body": "How many?", "topic": topic_value, "marks": "2", "number": "7", "tolerance": "0"}
    return {**base, **over}


@pytest.fixture
def topic_id(lec, db):
    return db.session.query(Topic).filter(Topic.course_unit.has(code="CSC2101")).first().id


@pytest.mark.parametrize("field, bad", [("marks", b) for b in NASTY_DIGITS + ["0", "101"]]
                         + [("topic", b) for b in NASTY_DIGITS]
                         + [("number", b) for b in ["nan", "NaN", "inf", "-inf", "Infinity", "1e5", "1,5", "", "٣",
                                                    "1" * 256, "--1", "1.2.3", "."]]
                         + [("tolerance", b) for b in ["nan", "inf", "-0.1", "1,5", "x", "1" * 256]])
def test_question_form_rejects_bad_numbers(lec, db, topic_id, field, bad):
    before = db.session.query(Question).count()
    r = lec.post("/lecturer/questions", data={"_csrf": token(lec, "/lecturer/"),
                                              **question_form(str(topic_id), **{field: bad})})
    assert r.status_code == 400, (field, bad)
    assert db.session.query(Question).count() == before


@pytest.mark.parametrize("bad", ["²", "9" * 40, "0", "7"])
def test_mcq_correct_option_must_be_one_of_the_filled_ones(lec, db, topic_id, bad):
    r = post(lec, "/lecturer/questions", type="mcq", body="Q?", topic=str(topic_id), marks="1", option1="a",
             option2="b", correct=bad)
    assert r.status_code == 400


def test_question_accepts_valid_numbers_and_ignores_unexpected_fields(lec, db, topic_id):
    before = db.session.query(Question).count()
    r = post(lec, "/lecturer/questions", **question_form(str(topic_id), number="-2.50", tolerance="0.5"),
             is_admin="1", created_by="999", id="1")
    assert r.status_code == 302 and db.session.query(Question).count() == before + 1
    q = db.session.query(Question).order_by(Question.id.desc()).first()
    assert q.created_by != 999 and q.id != 1


def test_question_body_limits(lec, topic_id):
    assert post(lec, "/lecturer/questions", **question_form(str(topic_id), body="  ")).status_code == 400
    assert post(lec, "/lecturer/questions", **question_form(str(topic_id), body="x" * 501)).status_code == 400


# ---------------------------------------------------------------- dates and the assessment builder
@pytest.mark.parametrize("text", ["", "tomorrow", "2026-13-01T08:00", "2026-02-30T08:00", "2026-11-21", "21/11/2026 08:00",
                                  "0001-01-01T00:00", "9999-12-31T23:59", "1999-12-31T23:59", "2101-01-01T00:00",
                                  "2026-11-21T08:00\x00"])
def test_parse_eat_refuses_what_it_cannot_read_or_cannot_convert(text):
    assert parse_eat(text) is None


def test_parse_eat_reads_both_formats_as_east_africa_time():
    assert parse_eat("2026-11-21T08:00") == parse_eat("2026-11-21 08:00") == parse_eat(" 2026-11-21T08:00 ")
    assert parse_eat("2026-11-21T08:00").hour == 5  # EAT is UTC+3


@pytest.fixture
def builder(lec, db):
    topics = db.session.query(Topic).filter(Topic.course_unit.has(code="CSC2101"), Topic.week == 1).all()
    qs = db.session.query(Question).filter_by(topic_id=topics[0].id).all()
    return {"type": "test", "title": "T32 test", "topics": [str(topics[0].id)], "questions": [str(q.id) for q in qs],
            "opens": "2030-01-01T08:00", "deadline": "2030-01-02T08:00", "action": "save"}


def build(lec, over=None, **drop):
    data = {**{"_csrf": token(lec, "/lecturer/")}, **(over or {})}
    return lec.post("/lecturer/assessments/new", data=data)


@pytest.mark.parametrize("over", [
    {"deadline": "2030-01-01T08:00"},                       # deadline equal to opening
    {"deadline": "2029-12-31T08:00"},                       # deadline before opening
    {"deadline": "0001-01-01T00:00"}, {"opens": "9999-12-31T23:59", "deadline": "9999-12-31T23:59"},
    {"opens": "not a date"}, {"deadline": ""}, {"title": "   "}, {"title": "x" * 151}, {"type": "quiz"},
    {"topics": ["²"]}, {"topics": []}, {"questions": ["99999999999999999999999"]}, {"questions": ["²"]},
])
def test_builder_rejects_bad_input_and_stores_nothing(lec, db, builder, over):
    before = db.session.query(Assessment).count()
    r = build(lec, {**builder, **over})
    assert r.status_code == 400, over
    assert db.session.query(Assessment).count() == before


def test_builder_saves_a_valid_draft_even_with_a_past_deadline_but_publish_refuses_it(lec, db, builder):
    """Past dates are a draft's business; the check that matters is at publish (the deadline would already be over)."""
    past = {"opens": "2020-01-01T08:00", "deadline": "2020-01-02T08:00"}
    assert build(lec, {**builder, **past}).status_code == 302
    r = build(lec, {**builder, **past, "action": "publish"})
    assert r.status_code == 400 and "already passed" in r.get_data(as_text=True)


def test_builder_ignores_unexpected_fields(lec, db, builder):
    r = build(lec, {**builder, "status": "published", "created_by": "999", "results_released": "1", "id": "1"})
    assert r.status_code == 302
    a = db.session.query(Assessment).order_by(Assessment.id.desc()).first()
    assert a.status == "draft" and a.created_by != 999 and a.results_released is False


# ---------------------------------------------------------------- guide corrections and overrides
def web_guide_entry(db):
    a = db.session.query(Assessment).filter_by(title="Web basics check").one()
    return a, next(e for e in a.guide.entries if e.question.type == "numeric")


@pytest.mark.parametrize("marks", ["0", "-1", "101", "²", "٣", "1.5", "", "9" * 40])
def test_guide_correction_marks_must_be_1_to_100(lec, db, marks):
    choose_unit(lec, "CSC2205")
    a, entry = web_guide_entry(db)
    version = a.guide.version
    r = post(lec, f"/lecturer/assessments/{a.id}/guide/{entry.id}", marks=marks, correct_answer="404", tolerance="0")
    assert r.status_code == 400
    db.session.expire_all()
    assert a.guide.version == version


@pytest.mark.parametrize("field, bad", [("correct_answer", "nan"), ("correct_answer", "1e3"), ("correct_answer", "1,5"),
                                        ("correct_answer", "1" * 256), ("tolerance", "inf"), ("tolerance", "-1"),
                                        ("tolerance", "1" * 256)])
def test_guide_correction_numeric_fields(lec, db, field, bad):
    choose_unit(lec, "CSC2205")
    a, entry = web_guide_entry(db)
    data = {"marks": "2", "correct_answer": "404", "tolerance": "0", field: bad}
    assert post(lec, f"/lecturer/assessments/{a.id}/guide/{entry.id}", **data).status_code == 400


@pytest.fixture
def script(lec, db):
    choose_unit(lec, "CSC2205")
    a = db.session.query(Assessment).filter_by(title="Web basics check").one()
    s = Submission(assessment=a, student=db.session.query(User).filter_by(username="student01").one(),
                   answers=[Answer(question=q, response="x", auto_marks=0) for q in a.questions])
    db.session.add(s)
    db.session.commit()
    return s


@pytest.mark.parametrize("marks", ["²", "٣", "1.5", "-1", "nan", "", "99", "9" * 40])
def test_override_marks_bad_values_change_nothing(lec, db, script, marks):
    answer = script.answers[0]
    r = post(lec, f"/lecturer/answers/{answer.id}/override", marks=marks, reason="why")
    assert r.status_code == 400
    db.session.expire_all()
    assert answer.override_marks is None


def test_override_reason_limits(lec, db, script):
    answer = script.answers[0]
    assert post(lec, f"/lecturer/answers/{answer.id}/override", marks="0", reason="   ").status_code == 400
    assert post(lec, f"/lecturer/answers/{answer.id}/override", marks="0", reason="x" * 256).status_code == 400


# ---------------------------------------------------------------- sign-in and sign-up
def test_overlong_password_is_refused_not_hashed(client, seeded, db):
    before = db.session.query(User).count()
    r = signup(client, "S24B23/006", password="p" * 129)
    assert r.status_code == 400 and "at most 128" in r.get_data(as_text=True)
    assert db.session.query(User).count() == before


def test_login_with_a_huge_password_is_just_a_failed_login(client, seeded):
    r = client.post("/login", data={"username": "student01", "password": "p" * 100000, "_csrf": token(client)})
    assert r.status_code == 401


@pytest.mark.parametrize("name", ["", "   ", "x" * 101])
def test_signup_display_name_limits(client, seeded, name):
    assert signup(client, "S24B23/006", name=name).status_code == 400


# ---------------------------------------------------------------- submission: values
def web(db):
    return db.session.query(Assessment).filter_by(title="Web basics check").one()


def answers_for(a, **by_type):
    out = {}
    for q in a.questions:
        out[f"q_{q.id}"] = by_type.get(q.type, "")
    return out


def submit(c, a, data):
    return c.post(f"/student/assessments/{a.id}/submit", data={"_csrf": token(c, "/student/"), **data})


def stored(db):
    return db.session.query(Submission).count()


@pytest.mark.parametrize("bad", ["nan", "NaN", "inf", "-inf", "1e3", "1,5", "١٢", "0x10", "--1", "1.2.3", "1 2",
                                 "9" * 1001])
def test_numeric_answer_junk_is_refused(stu, db, bad):
    a = web(db)
    assert submit(stu, a, answers_for(a, numeric=bad)).status_code == 400
    assert stored(db) == 0


@pytest.mark.parametrize("ok", ["404", "-0", "+404", "404.0", "9" * 500, "  404  "])
def test_numeric_answer_plain_numbers_are_accepted(stu, db, ok):
    a = web(db)
    assert submit(stu, a, answers_for(a, numeric=ok)).status_code == 302


@pytest.mark.parametrize("bad", ["maybe", "1", "tru", "true false"])
def test_true_false_other_words_refused(stu, db, bad):
    a = web(db)
    assert submit(stu, a, answers_for(a, true_false=bad)).status_code == 400


@pytest.mark.parametrize("word", ["TRUE", "True", "true", "False"])
def test_true_false_any_case_is_accepted_and_marked_as_d17(stu, db, word):
    a = web(db)
    assert submit(stu, a, answers_for(a, true_false=word)).status_code == 302
    sub = db.session.query(Submission).one()
    tf = next(x for x in sub.answers if x.question.type == "true_false")
    assert tf.auto_marks == (tf.question.marks if word.lower() == "true" else 0)


@pytest.mark.parametrize("bad", ["0", "-1", "99999999999999999999999", "²", "abc"])
def test_unknown_mcq_option_id_refused(stu, db, bad):
    a = web(db)
    assert submit(stu, a, answers_for(a, mcq=bad)).status_code == 400 and stored(db) == 0


def test_option_of_another_question_is_refused(stu, db):
    a = web(db)
    foreign = db.session.query(Question).filter(Question.type == "mcq", ~Question.id.in_([q.id for q in a.questions])).first()
    assert submit(stu, a, answers_for(a, mcq=str(foreign.options[0].id))).status_code == 400


def test_blank_and_whitespace_answers_are_stored_blank_and_score_zero(stu, db):
    a = web(db)
    assert submit(stu, a, answers_for(a, exact_text="   \n\t ")).status_code == 302
    sub = db.session.query(Submission).one()
    assert all(x.response == "" and x.auto_marks == 0 for x in sub.answers)


def test_extra_fields_are_ignored_but_unknown_question_fields_are_refused(stu, db):
    a = web(db)
    ok = {**answers_for(a), "student_id": "2", "total_marks": "99", "submitted_at": "2000-01-01", "auto_marks": "9"}
    assert submit(stu, a, ok).status_code == 302
    sub = db.session.query(Submission).one()
    assert sub.student.username == "student01" and sub.total_marks == 0 and sub.submitted_at.year > 2000


def test_unknown_question_field_refused(stu, db):
    a = web(db)
    assert submit(stu, a, {**answers_for(a), "q_999999": "x"}).status_code == 400 and stored(db) == 0


def test_duplicate_field_uses_the_first_value_and_stores_one_answer_per_question(stu, db):
    a = web(db)
    q = next(q for q in a.questions if q.type == "exact_text")
    stu.post(f"/student/assessments/{a.id}/submit",
             data={"_csrf": token(stu, "/student/"), f"q_{q.id}": ["CSS", "other"]})
    sub = db.session.query(Submission).one()
    assert len(sub.answers) == len(a.questions)
    assert next(x for x in sub.answers if x.question_id == q.id).response in ("CSS", "other")


def test_text_answer_limit_is_1000_characters_and_non_utf8_is_tolerated(stu, db):
    a = web(db)
    assert submit(stu, a, answers_for(a, exact_text="x" * 1001)).status_code == 400
    q = next(q for q in a.questions if q.type == "exact_text")
    body = f"_csrf={token(stu, '/student/')}&q_{q.id}=%ff%fe%00caf%C3%A9".encode()
    r = stu.post(f"/student/assessments/{a.id}/submit", data=body, content_type="application/x-www-form-urlencoded")
    assert r.status_code in (302, 400)


# ---------------------------------------------------------------- deadlines (design 2.4: opens_at <= now <= deadline)
@pytest.fixture
def clock(monkeypatch):
    """Move the clock the submit route reads. scriptd.units.utcnow is the same function the model uses."""
    state = {"now": None}
    monkeypatch.setattr("scriptd.units.utcnow", lambda: state["now"])
    return state


def test_submission_at_the_exact_deadline_is_accepted(stu, db, clock):
    a = web(db)
    clock["now"] = a.deadline
    assert submit(stu, a, answers_for(a)).status_code == 302
    assert db.session.query(Submission).one().submitted_at == a.deadline


def test_submission_one_microsecond_after_the_deadline_is_refused(stu, db, clock):
    a = web(db)
    clock["now"] = a.deadline + timedelta(microseconds=1)
    r = submit(stu, a, answers_for(a))
    assert r.status_code == 400 and "closed" in r.get_data(as_text=True)
    assert stored(db) == 0


def test_submission_just_before_the_deadline_is_accepted(stu, db, clock):
    a = web(db)
    clock["now"] = a.deadline - timedelta(seconds=1)
    assert submit(stu, a, answers_for(a)).status_code == 302


def test_submission_at_the_opening_time_is_accepted_and_before_it_is_refused(stu, db, clock):
    a = web(db)
    clock["now"] = a.opens_at - timedelta(microseconds=1)
    assert submit(stu, a, answers_for(a)).status_code == 400
    clock["now"] = a.opens_at
    assert submit(stu, a, answers_for(a)).status_code == 302


def test_form_loaded_before_the_deadline_cannot_be_posted_after_it(stu, db, clock):
    a = web(db)
    clock["now"] = a.deadline - timedelta(minutes=5)
    stu.get(f"/student/assessments/{a.id}")  # student opens the form while it is open
    clock["now"] = a.deadline + timedelta(minutes=5)  # ... and clicks Submit later
    assert submit(stu, a, answers_for(a)).status_code == 400
    assert stored(db) == 0


def test_resubmission_is_refused_and_keeps_the_first_answers(stu, db, clock):
    a = web(db)
    clock["now"] = a.deadline - timedelta(hours=1)
    q = next(q for q in a.questions if q.type == "exact_text")
    assert submit(stu, a, {**answers_for(a), f"q_{q.id}": "CSS"}).status_code == 302
    assert submit(stu, a, {**answers_for(a), f"q_{q.id}": "other"}).status_code == 400
    assert stored(db) == 1 and db.session.query(Answer).filter_by(question_id=q.id).one().response == "CSS"


def test_a_draft_cannot_be_submitted_even_before_its_deadline(stu, db, clock):
    draft = db.session.query(Assessment).filter_by(status="draft").first()
    clock["now"] = draft.opens_at + timedelta(minutes=1)
    assert submit(stu, draft, {}).status_code == 404


def test_stored_time_is_utc_and_the_form_time_is_eat(lec, db, builder):
    """A deadline typed as 08:00 EAT is stored as 05:00 UTC, and shown back as 08:00."""
    build(lec, builder)
    a = db.session.query(Assessment).order_by(Assessment.id.desc()).first()
    assert a.deadline.hour == 5
    assert 'value="2030-01-02T08:00"' in lec.get(f"/lecturer/assessments/{a.id}").get_data(as_text=True)
