"""T17: question bank tagged by topic (US-04)."""
from decimal import Decimal

import pytest

from scriptd.models import Question, Topic

from .test_auth import LECTURER, STUDENT, choose_unit, login, token


@pytest.fixture
def lecturer(client, seeded):
    login(client, *LECTURER)
    choose_unit(client)
    return client


@pytest.fixture
def week3(db, seeded):
    return db.session.query(Topic).filter_by(course_unit_id=1, week=3).one().id


def post(client, **data):
    return client.post("/lecturer/questions", data={**data, "_csrf": token(client, "/lecturer/questions")})


def only_new(db, before):
    return db.session.query(Question).filter(Question.id > before).one()


def last_id(db):
    return db.session.query(Question).count() and max(q.id for q in db.session.query(Question))


def test_bank_lists_every_seeded_question(lecturer):
    html = lecturer.get("/lecturer/questions").get_data(as_text=True)
    assert "Which clause filters rows?" in html
    assert html.count('<td class="rich">') == 17


def test_filter_by_topic_and_type(lecturer, db):
    """US-04 AC4."""
    week3 = db.session.query(Topic).filter_by(course_unit_id=1, week=3).one().id
    html = lecturer.get(f"/lecturer/questions?topic={week3}").get_data(as_text=True)
    assert html.count('<td class="rich">') == 4
    html = lecturer.get(f"/lecturer/questions?topic={week3}&type=numeric").get_data(as_text=True)
    assert html.count('<td class="rich">') == 1 and "How many rows does" in html
    html = lecturer.get("/lecturer/questions?type=mcq").get_data(as_text=True)
    assert html.count('<td class="rich">') == 5


def test_add_mcq(lecturer, db, week3):
    """US-04 AC1, AC2: 2 to 6 options, one correct; blank option lines are dropped."""
    before = last_id(db)
    r = post(lecturer, type="mcq", body="Which clause sorts?", topic=week3, marks="2", option1="WHERE",
             option2="ORDER BY", option3="", option4="GROUP BY", correct="2")
    assert r.status_code == 302
    q = only_new(db, before)
    assert [(o.position, o.text, o.is_correct) for o in q.options] == [
        (1, "WHERE", False), (2, "ORDER BY", True), (3, "GROUP BY", False)]
    assert q.marks == 2 and q.topic_id == week3 and q.correct_answer is None
    assert q.guide_answer() == str(q.options[1].id)


def test_add_true_false(lecturer, db, week3):
    before = last_id(db)
    assert post(lecturer, type="true_false", body="NULL equals NULL.", topic=week3, marks="1", tf="false").status_code == 302
    assert only_new(db, before).correct_answer == "false"


def test_add_exact_text_collapses_spaces(lecturer, db, week3):
    before = last_id(db)
    post(lecturer, type="exact_text", body="Name   the key.", topic=week3, marks="2", text_answer="  Primary   key ")
    q = only_new(db, before)
    assert q.body == "Name the key." and q.correct_answer == "Primary key"


def test_add_numeric_with_and_without_tolerance(lecturer, db, week3):
    before = last_id(db)
    post(lecturer, type="numeric", body="AVG of 2, 3, 3?", topic=week3, marks="2", number="2.67", tolerance="0.01")
    q = only_new(db, before)
    assert q.correct_answer == "2.67" and q.tolerance == Decimal("0.01")
    before = last_id(db)
    post(lecturer, type="numeric", body="Rows left?", topic=week3, marks="1", number="-7")
    q = only_new(db, before)
    assert q.correct_answer == "-7" and q.tolerance == Decimal("0")


@pytest.mark.parametrize("data, field", [
    (dict(type="mcq", body="Q?", marks="1", option1="A", option2="B", correct=""), "options"),          # no correct option
    (dict(type="mcq", body="Q?", marks="1", option1="A", option2="", correct="1"), "options"),           # one option only
    (dict(type="mcq", body="Q?", marks="1", option1="A", option2="B", option3="", correct="3"), "options"),  # correct is blank
    (dict(type="true_false", body="Q?", marks="1"), "tf"),
    (dict(type="exact_text", body="Q?", marks="1", text_answer="   "), "text_answer"),
    (dict(type="numeric", body="Q?", marks="1", number="seven"), "number"),
    (dict(type="numeric", body="Q?", marks="1", number="1,5"), "number"),
    (dict(type="numeric", body="Q?", marks="1", number="NaN"), "number"),
    (dict(type="numeric", body="Q?", marks="1", number="7", tolerance="-1"), "tolerance"),
    (dict(type="numeric", body="Q?", marks="1", number="7", tolerance="x"), "tolerance"),
    (dict(type="exact_text", body="", marks="1", text_answer="a"), "body"),
    (dict(type="exact_text", body="Q?", marks="0", text_answer="a"), "marks"),
    (dict(type="exact_text", body="Q?", marks="1.5", text_answer="a"), "marks"),
    (dict(type="exact_text", body="Q?", marks="", text_answer="a"), "marks"),
    (dict(type="essay", body="Q?", marks="1", text_answer="a"), "type"),
])
def test_invalid_questions_are_refused_with_a_message(lecturer, db, week3, data, field):
    """US-04 AC3."""
    r = post(lecturer, topic=week3, **data)
    assert r.status_code == 400
    assert f'id="{field}-error"' in r.get_data(as_text=True)
    assert db.session.query(Question).count() == 21


def test_missing_or_unknown_topic_is_refused(lecturer, db):
    r = post(lecturer, type="true_false", body="Q?", marks="1", tf="true", topic="9999")
    assert r.status_code == 400 and 'id="topic-error"' in r.get_data(as_text=True)
    assert db.session.query(Question).count() == 21


def test_form_keeps_what_was_typed_after_an_error(lecturer, week3):
    html = post(lecturer, type="numeric", body="Keep me", topic=week3, marks="3", number="abc").get_data(as_text=True)
    assert 'value="Keep me"' in html and 'value="abc"' in html and 'name="type" value="numeric" checked' in html


def test_questions_page_needs_the_lecturer_role(client, seeded):
    assert client.get("/lecturer/questions").status_code == 302
    login(client, *STUDENT)
    assert client.get("/lecturer/questions").status_code == 403
    assert client.post("/lecturer/questions", data={"_csrf": token(client, "/student/")}).status_code == 403


def test_post_without_csrf_token_is_refused(lecturer, week3):
    r = lecturer.post("/lecturer/questions", data={"type": "true_false", "body": "Q", "topic": week3, "marks": "1", "tf": "true"})
    assert r.status_code == 400
