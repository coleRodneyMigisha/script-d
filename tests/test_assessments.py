"""T18: assessment builder (US-05)."""
from datetime import timedelta

import pytest

from scriptd.models import Assessment, GuideEntry, MarkingGuide, Question, Topic, utcnow

from .test_auth import LECTURER, STUDENT, choose_unit, login, token

NEW = "/lecturer/assessments/new"
OPENS, DEADLINE = "2030-03-04T08:00", "2030-03-06T17:00"  # EAT, far in the future so publishing is allowed


@pytest.fixture
def lecturer(client, seeded):
    login(client, *LECTURER)
    choose_unit(client)
    return client


def topic_id(db, week):
    return db.session.query(Topic).filter_by(course_unit_id=1, week=week).one().id


def qids(db, *bodies):
    return [db.session.query(Question).filter(Question.body.like(f"{b}%")).one().id for b in bodies]


def send(client, url=NEW, **data):
    data.setdefault("type", "test")
    data.setdefault("title", "Week 3 practice")
    data.setdefault("opens", OPENS)
    data.setdefault("deadline", DEADLINE)
    return client.post(url, data={**data, "_csrf": token(client, "/lecturer/assessments")})


def new_one(db):
    return db.session.query(Assessment).order_by(Assessment.id.desc()).first()


def test_list_shows_the_seeded_assessments_in_east_africa_time(lecturer):
    html = lecturer.get("/lecturer/assessments").get_data(as_text=True)
    assert "Week 3 quiz: SQL basics" in html and "Mid-semester exam" in html
    assert "08:00" in html and "17:00" in html  # stored as 05:00 and 14:00 UTC


def test_builder_offers_only_questions_from_the_chosen_topics(lecturer, db):
    """US-05 AC2."""
    w3 = topic_id(db, 3)
    html = send(lecturer, action="show", topics=[str(w3)]).get_data(as_text=True)
    assert "Which clause filters rows?" in html and "Name the command that removes a table." in html
    assert "In an ER diagram" not in html and "SQL keywords are case-sensitive" not in html
    assert db.session.query(Assessment).count() == 4  # 'show' saves nothing


def test_save_draft_stores_utc_and_computes_total_marks(lecturer, db):
    """US-05 AC1, AC3."""
    w3 = topic_id(db, 3)
    picked = qids(db, "Which clause filters rows?", "Name the command that removes", "ORDER BY sorts")
    r = send(lecturer, action="save", topics=[str(w3)], questions=[str(i) for i in picked], type="assignment")
    assert r.status_code == 302
    a = new_one(db)
    assert (a.type, a.status, a.title) == ("assignment", "draft", "Week 3 practice")
    assert a.opens_at.isoformat() == "2030-03-04T05:00:00" and a.deadline.isoformat() == "2030-03-06T14:00:00"
    assert a.total_marks == 2 + 2 + 1 and [q.id for q in a.questions] == picked and a.guide is None
    assert "5 marks" in lecturer.get("/lecturer/assessments").get_data(as_text=True)


def test_all_three_types_can_be_created(lecturer, db):
    """US-05 AC5."""
    w1 = topic_id(db, 1)
    for kind in ("test", "assignment", "exam"):
        assert send(lecturer, action="save", type=kind, topics=[str(w1)]).status_code == 302
    assert {a.type for a in db.session.query(Assessment)} == {"test", "assignment", "exam"}


def test_draft_can_be_changed_and_reordered(lecturer, db):
    w3, w4 = topic_id(db, 3), topic_id(db, 4)
    first = qids(db, "Which clause filters rows?", "Name the command that removes")
    send(lecturer, action="save", topics=[str(w3)], questions=[str(i) for i in first])
    a = new_one(db)
    second = qids(db, "Which clause filters rows?", "Which join keeps")
    r = send(lecturer, f"/lecturer/assessments/{a.id}", action="save", title="Renamed", topics=[str(w3), str(w4)],
             questions=[str(i) for i in second])
    assert r.status_code == 302
    db.session.expire_all()
    a = db.session.get(Assessment, a.id)
    assert a.title == "Renamed" and a.total_marks == 4 and {t.week for t in a.topics} == {3, 4}
    assert [q.id for q in a.questions] == second


def test_publish_locks_and_creates_the_marking_guide(lecturer, db):
    """US-05 AC4, DM-4, integrity rule 2."""
    w3 = topic_id(db, 3)
    picked = qids(db, "Which clause filters rows?", "Name the command that removes", "Table t has 12 rows")
    r = send(lecturer, action="publish", topics=[str(w3)], questions=[str(i) for i in picked])
    assert r.status_code == 302
    a = new_one(db)
    assert a.status == "published" and a.guide.version == 1
    entries = {e.question_id: e for e in a.guide.entries}
    assert set(entries) == set(picked)
    mcq = db.session.get(Question, picked[0])
    assert entries[picked[0]].correct_answer == str(next(o.id for o in mcq.options if o.is_correct))
    assert entries[picked[1]].correct_answer == "DROP TABLE" and entries[picked[2]].correct_answer == "7"
    assert all(e.marks == db.session.get(Question, e.question_id).marks for e in entries.values())


def test_published_assessment_is_read_only(lecturer, db):
    w3 = topic_id(db, 3)
    picked = qids(db, "Which clause filters rows?")
    send(lecturer, action="publish", topics=[str(w3)], questions=[str(i) for i in picked])
    a = new_one(db)
    html = lecturer.get(f"/lecturer/assessments/{a.id}").get_data(as_text=True)
    assert "The topics and questions are locked" in html and "<form method=\"post\" novalidate id=\"builder\"" not in html
    r = send(lecturer, f"/lecturer/assessments/{a.id}", action="save", title="Sneaky", topics=[str(w3)])
    assert r.status_code == 400 and "locked" in r.get_data(as_text=True)
    db.session.expire_all()
    assert db.session.get(Assessment, a.id).title == "Week 3 practice"


@pytest.mark.parametrize("data, field", [
    (dict(type="quiz"), "type"),
    (dict(title="   "), "title"),
    (dict(title="x" * 151), "title"),
    (dict(opens=""), "opens"),
    (dict(deadline="soon"), "deadline"),
    (dict(deadline=OPENS), "deadline"),                      # not after the opening time
    (dict(deadline="2030-03-03T08:00"), "deadline"),         # before the opening time
    (dict(topics=[]), "topics"),
])
def test_invalid_drafts_are_refused(lecturer, db, data, field):
    base = dict(action="save", topics=[str(topic_id(db, 3))])
    base.update(data)
    r = send(lecturer, **base)
    assert r.status_code == 400 and f'id="{field}-error"' in r.get_data(as_text=True)
    assert db.session.query(Assessment).count() == 4


def test_questions_from_other_topics_are_refused(lecturer, db):
    other = qids(db, "In an ER diagram")  # week 2
    r = send(lecturer, action="save", topics=[str(topic_id(db, 3))], questions=[str(other[0])])
    assert r.status_code == 400 and 'id="questions-error"' in r.get_data(as_text=True)
    assert db.session.query(Assessment).count() == 4


def test_publish_needs_a_question_and_a_future_deadline(lecturer, db):
    w3 = str(topic_id(db, 3))
    r = send(lecturer, action="publish", topics=[w3])
    assert r.status_code == 400 and "at least one question" in r.get_data(as_text=True)
    past = (utcnow() + timedelta(hours=3) - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
    r = send(lecturer, action="publish", topics=[w3], questions=[str(qids(db, "Which clause filters rows?")[0])],
             opens=(utcnow() - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M"), deadline=past)
    assert r.status_code == 400 and 'id="deadline-error"' in r.get_data(as_text=True)
    assert db.session.query(Assessment).count() == 4 and db.session.query(MarkingGuide).count() == 3


def test_form_keeps_what_was_typed_after_an_error(lecturer, db):
    html = send(lecturer, action="save", title="Keep me", topics=[str(topic_id(db, 3))], deadline="soon",
                type="exam").get_data(as_text=True)
    assert 'value="Keep me"' in html and 'value="exam" checked' in html


def test_assessment_pages_need_the_lecturer_role(client, seeded):
    for url in ("/lecturer/assessments", NEW, "/lecturer/assessments/1"):
        assert client.get(url).status_code == 302
    login(client, *STUDENT)
    for url in ("/lecturer/assessments", NEW, "/lecturer/assessments/1"):
        assert client.get(url).status_code == 403
    assert client.post(NEW, data={"_csrf": token(client, "/student/")}).status_code == 403


def test_unknown_assessment_is_404(lecturer):
    assert lecturer.get("/lecturer/assessments/999").status_code == 404
    assert send(lecturer, "/lecturer/assessments/999", action="save").status_code == 404
