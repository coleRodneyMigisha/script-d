"""Regression tests for the 25 Nov 2026 UAT and review findings (change-request pack CR-UI-01 to CR-UI-10).
Each guide appends its own block to this file."""
import re

from scriptd.models import Answer, Assessment, Question, Submission, Topic, User

from .helpers import QUIZ, submit_directly
from .test_auth import LECTURER, STUDENT, choose_unit, login, logout, token


def as_lecturer(client):
    login(client, *LECTURER)
    choose_unit(client)
    return client


# ---- CR-UI-01 shell and navigation
def test_student_menu_has_no_lecturer_labels(client, seeded):
    login(client, *STUDENT)
    html = client.get("/student/").get_data(as_text=True)
    for label in (">Topics<", ">Question bank<", ">Assessments<", ">Course units<"):
        assert label not in html


def test_lecturer_menu_has_no_student_labels_and_sits_before_the_page(client, seeded):
    as_lecturer(client)
    html = client.get("/lecturer/").get_data(as_text=True)
    for label in (">Dashboard<", ">Topics<", ">Question bank<", ">Assessments<"):
        assert label in html
    assert ">Gradebook<" not in html and ">Calendar<" not in html
    assert html.index('<nav aria-label="Main">') < html.index('<main id="main"')  # the menu is on the left


def test_the_shell_shows_who_is_signed_in(client, seeded):
    login(client, "student02", "student-demo")
    assert "student02" in client.get("/student/").get_data(as_text=True)


def test_only_the_local_ui_face_carries_text():
    css = open("scriptd/static/css/paper.css").read()
    assert "Atkinson Hyperlegible" in css and "Kalam" not in css
    assert "font-family: var(--font-ui)" in css


# ---- CR-UI-02 login
def test_failed_login_error_comes_before_the_fields(client, seeded):
    html = client.post("/login", data={"username": "x", "password": "y", "_csrf": token(client, "/login")}).get_data(as_text=True)
    assert 'id="login-error"' in html and html.index('id="login-error"') < html.index('id="username"')
    assert 'name="_csrf"' in html and 'for="username"' in html and 'for="password"' in html


def test_visiting_login_while_signed_in_says_who_you_are(client, seeded):
    login(client, *STUDENT)
    r = client.get("/login")
    assert r.status_code == 302
    page = client.get(r.headers["Location"]).get_data(as_text=True)
    assert "already signed in as" in page and "student01" in page

# ---- CR-UI-04 topics
def test_topics_page_has_one_sticky_note_before_the_form(client, seeded):
    html = as_lecturer(client).get("/lecturer/topics").get_data(as_text=True)
    assert html.count('id="topic-help"') == 1
    assert html.index('id="topic-help"') < html.index('id="topic-form-title"') < html.index('id="topic-list-title"')


def test_topic_form_marks_week_and_title_required(client, seeded):
    html = as_lecturer(client).get("/lecturer/topics").get_data(as_text=True)
    assert 'id="week" name="week" required' in html
    assert re.search(r'<input class="blank" id="title" name="title"[^>]* required', html)
    assert 'novalidate' in html


# ---- CR-UI-05 questions
def test_question_without_a_topic_saves_nothing(client, seeded, db):
    c = as_lecturer(client)
    before = db.session.query(Question).count()
    r = c.post("/lecturer/questions", data={"type": "true_false", "body": "Q?", "marks": "1", "tf": "true",
                                            "topic": "", "_csrf": token(c, "/lecturer/questions")})
    html = r.get_data(as_text=True)
    assert r.status_code == 400 and "Choose the topic this question belongs to." in html
    assert 'aria-describedby="topic-error"' in html and "Q?" in html
    assert db.session.query(Question).count() == before


def test_topic_is_the_first_field_and_starts_empty(client, seeded):
    html = as_lecturer(client).get("/lecturer/questions").get_data(as_text=True)
    assert "Choose a topic</option>" in html and html.index('id="topic"') < html.index('id="body"')


def test_rich_text_allows_only_bold_and_italic():
    from scriptd.questions import rich
    assert str(rich("a **b** and *c*")) == "a <strong>b</strong> and <em>c</em>"
    assert "<script>" not in str(rich("<script>alert(1)</script> **x**"))
    assert "&lt;script&gt;" in str(rich("<script>"))


# ---- CR-UI-06 schedule
def test_equal_and_reversed_times_are_refused_with_the_new_message(client, seeded, db):
    from .test_assessments import DEADLINE, OPENS, send, topic_id
    c = as_lecturer(client)
    before = db.session.query(Assessment).count()
    for opens, closes in ((OPENS, OPENS), (DEADLINE, OPENS)):
        r = send(c, opens=opens, deadline=closes, topics=[topic_id(db, 3)], action="save")
        assert r.status_code == 400 and "Closing time must be later than opening time." in r.get_data(as_text=True)
    assert db.session.query(Assessment).count() == before


def test_builder_uses_plain_date_labels_and_says_publishing_is_not_release(client, seeded):
    html = as_lecturer(client).get("/lecturer/assessments/new").get_data(as_text=True)
    assert ">Opens on<" in html and ">Closes on<" in html and "East Africa Time" in html
    assert "does <b>not</b> release results" in html


# ---- CR-UI-07 results, guide, override
def first_published(db):
    return db.session.query(Assessment).filter_by(title=QUIZ).one()


def test_results_page_has_back_guide_csv_and_release_labels(client, seeded, db):
    a = first_published(db)
    html = as_lecturer(client).get(f"/lecturer/assessments/{a.id}/results").get_data(as_text=True)
    for text in ("Back to assessments", "Open marking guide", "Download CSV", "Results hidden from students", "Release results"):
        assert text in html


def test_release_changes_the_label_and_confirms(client, seeded, db):
    a = first_published(db)
    c = as_lecturer(client)
    c.post(f"/lecturer/assessments/{a.id}/release", data={"_csrf": token(c, "/lecturer/")})
    html = c.get(f"/lecturer/assessments/{a.id}/results").get_data(as_text=True)
    assert "Results released to students" in html
    assert ">Release results<" not in html


def test_guide_page_has_back_to_results_and_a_policy_note(client, seeded, db):
    a = first_published(db)
    html = as_lecturer(client).get(f"/lecturer/assessments/{a.id}/guide").get_data(as_text=True)
    assert "Back to results" in html and "re-marks all of them" in html and "overrides" in html


def test_student_cannot_open_the_guide_by_url(client, seeded, db):
    a = first_published(db)
    login(client, *STUDENT)
    r = client.get(f"/lecturer/assessments/{a.id}/guide")
    assert r.status_code == 403 and "Which clause filters rows" not in r.get_data(as_text=True)


def test_override_needs_a_reason_and_confirms_when_saved(client, seeded, db):
    a, sub = submit_directly(db, "student01")
    answer = sub.answers[0]
    c = as_lecturer(client)
    url = f"/lecturer/answers/{answer.id}/override"
    r = c.post(url, data={"marks": "1", "reason": "  ", "_csrf": token(c, "/lecturer/")})
    assert r.status_code == 400 and "Give a reason for the override." in r.get_data(as_text=True)
    r = c.post(url, data={"marks": "0", "reason": "Checked by hand", "_csrf": token(c, "/lecturer/")}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert "Saved: student01" in html and "automatic mark" in html


def test_results_menu_lists_published_assessments(client, seeded):
    html = as_lecturer(client).get("/lecturer/results").get_data(as_text=True)
    assert QUIZ in html and "Mid-semester exam" not in html


# ---- UAT S3/S4: a student must be able to tell which assessment they opened
def test_student_sees_how_many_questions_the_quiz_has(client, seeded, db):
    a = db.session.query(Assessment).filter_by(title=QUIZ).one()
    login(client, *STUDENT)
    html = client.get(f"/student/assessments/{a.id}").get_data(as_text=True)
    assert "5 questions" in html and html.count("<fieldset") == 5 and "Question 1 of 5" in html
    unit_html = client.get(f"/student/units/{a.course_unit_id}").get_data(as_text=True)
    assert "5 questions" in unit_html and "3 questions" in unit_html


# ---- CR-UI-10 course units
def test_course_units_page_has_create_and_join_cards(client, seeded):
    html = as_lecturer(client).get("/lecturer/units").get_data(as_text=True)
    assert "Create a new course unit" in html and "You will become one of its lecturers." in html
    assert "Join an existing course unit" in html and "do not need to approve" in html


def test_student_cannot_post_to_unit_management(client, seeded):
    login(client, *STUDENT)
    for path in ("/lecturer/units/add", "/lecturer/units/join", "/lecturer/units"):
        r = client.post(path, data={"code": "X", "name": "Y", "unit_id": "1", "_csrf": token(client, "/student/")})
        assert r.status_code in (403, 405), path


def test_the_course_units_menu_item_is_marked_current(client, seeded):
    html = as_lecturer(client).get("/lecturer/units").get_data(as_text=True)
    assert re.search(r'<a href="/lecturer/units" aria-current="page">Course units</a>', html)
