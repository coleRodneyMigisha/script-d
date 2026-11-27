"""CR-03: course units. Lecturers choose the unit they set for; students open the units they take."""
import re

from scriptd.models import Assessment, CourseUnit, Question, Submission, Topic, User

from .test_auth import LECTURER, STUDENT, choose_unit, login, logout, token

LECTURER_2 = ("lecturer02", "lecturer-demo")
DB, WEB = "CSC2101", "CSC2205"


def rows(html):
    return len(re.findall(r'<td class="rich">', html))


def test_course_unit_landing_has_no_sidebar_and_role_appropriate_unit_actions(client, seeded):
    login(client, *LECTURER)
    lecturer_page = client.get("/units").get_data(as_text=True)
    assert "script'd" in lecturer_page
    assert "CSC2101" in lecturer_page and "CSC2205" in lecturer_page
    assert "sidebar" not in lecturer_page
    assert 'action="/lecturer/unit"' in lecturer_page
    logout(client)
    login(client, *STUDENT)
    student_page = client.get("/units").get_data(as_text=True)
    assert "script'd" in student_page
    assert "CSC2101" in student_page
    assert "sidebar" not in student_page
    assert 'href="/student/units/' in student_page


def test_lecturer_with_two_units_must_choose_before_using_unit_pages(client, seeded):
    login(client, *LECTURER)
    for url in ("/lecturer/topics", "/lecturer/questions", "/lecturer/assessments"):
        r = client.get(url)
        assert r.status_code == 302 and r.headers["Location"] == "/lecturer/", url
    home = client.get("/lecturer/").get_data(as_text=True)
    assert "Choose or join a course unit" in home
    assert 'href="/units"' in home
    assert "CSC2101 · Introduction to Databases" not in home
    assert "CSC2205 · Web Application Development" not in home


def test_lecturer_with_one_unit_is_not_asked(client, seeded):
    login(client, *LECTURER_2)
    html = client.get("/lecturer/assessments").get_data(as_text=True)
    assert "Setting for <b>CSC2101" in html and "change" not in html


def test_chosen_unit_is_shown_with_a_way_to_change_it(client, seeded):
    login(client, *LECTURER)
    r = choose_unit(client, WEB)
    assert r.status_code == 302 and r.headers["Location"] == "/lecturer/"
    html = client.get("/lecturer/assessments").get_data(as_text=True)
    assert "Setting for <b>CSC2205 · Web Application Development</b>" in html and "change" in html


def test_a_lecturer_cannot_choose_a_unit_they_do_not_teach(client, seeded, db):
    login(client, *LECTURER_2)
    web = db.session.query(CourseUnit).filter_by(code=WEB).one()
    r = client.post("/lecturer/unit", data={"unit_id": web.id, "_csrf": token(client, "/lecturer/")})
    assert r.status_code == 302 and r.headers["Location"] == "/lecturer/"
    assert "Setting for <b>CSC2101" in client.get("/lecturer/assessments").get_data(as_text=True)


def test_unit_choice_needs_a_csrf_token(client, seeded):
    login(client, *LECTURER)
    assert client.post("/lecturer/unit", data={"unit_id": 1}).status_code == 400


def test_topics_questions_and_assessments_follow_the_chosen_unit(client, seeded):
    login(client, *LECTURER)
    choose_unit(client, DB)
    assert rows(client.get("/lecturer/questions").get_data(as_text=True)) == 17
    assert "Web basics check" not in client.get("/lecturer/assessments").get_data(as_text=True)
    assert "HTML and CSS" not in client.get("/lecturer/topics").get_data(as_text=True)
    choose_unit(client, WEB)
    assert rows(client.get("/lecturer/questions").get_data(as_text=True)) == 4
    html = client.get("/lecturer/assessments").get_data(as_text=True)
    assert "Web basics check" in html and "Week 3 quiz" not in html
    assert "HTML and CSS" in client.get("/lecturer/topics").get_data(as_text=True)


def test_new_topic_and_assessment_belong_to_the_chosen_unit(client, seeded, db):
    login(client, *LECTURER)
    choose_unit(client, WEB)
    tok = token(client, "/lecturer/topics")
    client.post("/lecturer/topics", data={"week": "4", "title": "Sessions", "_csrf": tok})
    web = db.session.query(CourseUnit).filter_by(code=WEB).one()
    assert db.session.query(Topic).filter_by(title="Sessions").one().course_unit_id == web.id
    topic = db.session.query(Topic).filter_by(title="Sessions").one()
    r = client.post("/lecturer/assessments/new", data={
        "action": "save", "type": "test", "title": "Sessions quiz", "opens": "2030-03-04T08:00",
        "deadline": "2030-03-06T17:00", "topics": [str(topic.id)], "_csrf": tok})
    assert r.status_code == 302
    assert db.session.query(Assessment).filter_by(title="Sessions quiz").one().course_unit_id == web.id


def test_other_units_topics_questions_and_assessments_are_not_found(client, seeded, db):
    login(client, *LECTURER)
    choose_unit(client, WEB)
    db_topic = db.session.query(Topic).filter_by(course_unit_id=1).first()
    db_assessment = db.session.query(Assessment).filter_by(course_unit_id=1).first()
    tok = token(client, "/lecturer/topics")
    assert client.get(f"/lecturer/topics?edit={db_topic.id}").status_code == 404
    assert client.post(f"/lecturer/topics/{db_topic.id}/delete", data={"_csrf": tok}).status_code == 404
    assert client.get(f"/lecturer/assessments/{db_assessment.id}").status_code == 404
    r = client.post("/lecturer/questions", data={"type": "true_false", "body": "Q", "tf": "true", "marks": "1",
                                                 "topic": str(db_topic.id), "_csrf": tok})
    assert r.status_code == 400 and 'id="topic-error"' in r.get_data(as_text=True)


def test_two_lecturers_share_a_unit_and_see_each_others_assessments(client, seeded, db):
    login(client, *LECTURER_2)
    html = client.get("/lecturer/assessments").get_data(as_text=True)
    assert "Week 3 quiz: SQL basics" in html and "Demo Lecturer" in html and "Second Lecturer" in html
    assert rows(client.get("/lecturer/questions").get_data(as_text=True)) == 17  # one shared bank


def test_a_lecturer_cannot_change_another_lecturers_assessment(client, seeded, db):
    login(client, *LECTURER_2)
    exam = db.session.query(Assessment).filter_by(title="Mid-semester exam").one()  # a draft by lecturer01
    page = client.get(f"/lecturer/assessments/{exam.id}").get_data(as_text=True)
    assert "Only they can change it" in page and 'id="builder"' not in page
    r = client.post(f"/lecturer/assessments/{exam.id}", data={
        "action": "save", "type": "exam", "title": "Taken over", "opens": "2030-03-04T08:00",
        "deadline": "2030-03-06T17:00", "topics": ["1"], "_csrf": token(client, "/lecturer/assessments")})
    assert r.status_code == 403
    db.session.expire_all()
    assert db.session.get(Assessment, exam.id).title == "Mid-semester exam"


def test_a_unit_has_several_lecturers_and_a_lecturer_several_units(db, seeded):
    units = {u.code: u for u in db.session.query(CourseUnit)}
    assert [l.username for l in units[DB].lecturers] == ["lecturer01", "lecturer02"] or \
        {l.username for l in units[DB].lecturers} == {"lecturer01", "lecturer02"}
    assert {l.username for l in units[WEB].lecturers} == {"lecturer01"}
    lecturer = db.session.query(User).filter_by(username="lecturer01").one()
    assert {u.code for u in db.session.query(CourseUnit).filter(CourseUnit.lecturers.contains(lecturer))} == {DB, WEB}


# ---------------------------------------------------------------- the student's side
def test_student_dashboard_lists_the_units_they_take(client, seeded):
    login(client, "student01", "student-demo")
    html = client.get("/units").get_data(as_text=True)
    assert all(value in html for value in ("CSC2101", "Introduction to Databases", "CSC2205", "Web Application Development"))
    logout(client)
    login(client, "student15", "student-demo")
    html = client.get("/units").get_data(as_text=True)
    own_units = html.split('<section class="landing-section" aria-labelledby="your-units-title">', 1)[1].split("</section>", 1)[0]
    browse_units = html.split('<section class="landing-section landing-browse"', 1)[1]
    assert "CSC2101" in own_units and "CSC2205" not in own_units
    assert "CSC2205" in browse_units


def test_unit_page_shows_published_assessments_with_the_lecturer_underneath(client, seeded, db):
    login(client, *STUDENT)
    unit = db.session.query(CourseUnit).filter_by(code=DB).one()
    html = client.get(f"/student/units/{unit.id}").get_data(as_text=True)
    assert "Week 3 quiz: SQL basics" in html and "Assignment 1: ER design" in html
    assert "Mid-semester exam" not in html  # a draft is hidden (US-05 AC4)
    quiz = html.split("Week 3 quiz: SQL basics")[1].split("</li>", 1)[0]
    assert "Set by Demo Lecturer" in quiz
    assignment = html.split("Assignment 1: ER design")[1].split("</li>", 1)[0]
    assert "Set by Second Lecturer" in assignment and '<span class="badge"><b>not started</b></span>' in html.split("Assignment 1: ER design")[1]


def test_unit_page_status_follows_submissions_and_the_clock(client, seeded, db):
    login(client, *STUDENT)
    unit = db.session.query(CourseUnit).filter_by(code=DB).one()
    quiz = db.session.query(Assessment).filter_by(title="Week 3 quiz: SQL basics").one()
    student = db.session.query(User).filter_by(username="student01").one()
    db.session.add(Submission(assessment_id=quiz.id, student_id=student.id))
    db.session.commit()
    html = client.get(f"/student/units/{unit.id}").get_data(as_text=True)
    assert '<span class="badge"><b>submitted</b></span>' in html.split("Week 3 quiz: SQL basics")[1]


def test_student_cannot_open_a_unit_they_do_not_take(client, seeded, db):
    web = db.session.query(CourseUnit).filter_by(code=WEB).one()
    login(client, "student15", "student-demo")
    assert client.get(f"/student/units/{web.id}").status_code == 404
    assert client.get("/student/units/999").status_code == 404


def test_lecturer_cannot_open_student_unit_pages_and_student_cannot_choose_units(client, seeded):
    login(client, *LECTURER)
    assert client.get("/student/units/1").status_code == 403
    logout(client, "/lecturer/")
    login(client, *STUDENT)
    assert client.post("/lecturer/unit", data={"unit_id": 1, "_csrf": token(client, "/student/")}).status_code == 403


def test_student_can_browse_and_immediately_enrol_in_another_unit(client, seeded, db):
    login(client, "student15", "student-demo")
    page = client.get("/units").get_data(as_text=True)
    assert "Enroll in a course unit" in page
    assert "CSC2101" in page and "CSC2205" in page
    assert 'action="/student/units/enroll"' in page

    web = db.session.query(CourseUnit).filter_by(code=WEB).one()
    response = client.post("/student/units/enroll", data={
        "unit_id": web.id, "_csrf": token(client, "/units")
    })
    assert response.status_code == 302 and response.headers["Location"] == "/units"
    db.session.expire_all()
    student = db.session.query(User).filter_by(username="student15").one()
    assert {unit.code for unit in student_units(db, student)} == {DB, WEB}


def student_units(db, student):
    return db.session.query(CourseUnit).filter(CourseUnit.students.contains(student)).all()


def test_student_cannot_enrol_in_the_same_unit_twice(client, seeded, db):
    login(client, "student15", "student-demo")
    web = db.session.query(CourseUnit).filter_by(code=WEB).one()
    data = {"unit_id": web.id, "_csrf": token(client, "/units")}
    assert client.post("/student/units/enroll", data=data).status_code == 302
    assert client.post("/student/units/enroll", data=data).status_code == 302
    db.session.expire_all()
    student = db.session.query(User).filter_by(username="student15").one()
    assert len([unit for unit in student_units(db, student) if unit.code == WEB]) == 1


def test_lecturer_can_browse_and_immediately_join_another_unit(client, seeded, db):
    login(client, *LECTURER_2)
    page = client.get("/units").get_data(as_text=True)
    assert "Join a course unit" in page
    assert "CSC2101" in page and "CSC2205" in page
    assert 'action="/lecturer/units/join"' in page

    response = client.post("/lecturer/units/join", data={
        "unit_id": db.session.query(CourseUnit).filter_by(code=WEB).one().id,
        "_csrf": token(client, "/units"),
    })
    assert response.status_code == 302 and response.headers["Location"] == "/units"
    db.session.expire_all()
    lecturer = db.session.query(User).filter_by(username="lecturer02").one()
    assert {unit.code for unit in lecturer_units(db, lecturer)} == {DB, WEB}


def lecturer_units(db, lecturer):
    return db.session.query(CourseUnit).filter(CourseUnit.lecturers.contains(lecturer)).all()


def test_landing_browse_lists_exclude_units_already_joined_or_enrolled(client, seeded):
    login(client, *LECTURER)
    lecturer_page = client.get("/units").get_data(as_text=True)
    assert lecturer_page.count("CSC2101") == 1
    assert lecturer_page.count("CSC2205") == 1
    logout(client)
    login(client, *STUDENT)
    student_page = client.get("/units").get_data(as_text=True)
    assert student_page.count("CSC2101") == 1
    assert student_page.count("CSC2205") == 1
