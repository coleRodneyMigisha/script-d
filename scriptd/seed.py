"""Synthetic seed data (NFR-02: no real student data, risk R10).

Two course units (CR-03). "Introduction to Databases" is the course the wireframes show: 6 weekly topics, 17
questions covering all four types, and the three assessments on the lecturer home wireframe. It has two lecturers
(one of them also teaches "Web Application Development", a small second unit) and all 20 students; the first 10
students also take the second unit.

Content is fixed; only the assessment dates move, relative to the day the seed runs, so the demo always has one
open test, one open assignment and one draft exam. Submissions are not seeded: they need the marking engine (T22),
and the hand-marked set for the accuracy test comes in T25.
"""
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from .extensions import db
from .models import (Assessment, AssessmentQuestion, CourseUnit, MarkingGuide, Option, Question, RegistrationNumber,
                     Topic, User, build_guide, utcnow)

LECTURER = ("lecturer01", "Demo Lecturer", "lecturer-demo")
LECTURER_2 = ("lecturer02", "Second Lecturer", "lecturer-demo")
DB_UNIT = ("CSC2101", "Introduction to Databases")
WEB_UNIT = ("CSC2205", "Web Application Development")
WEB_STUDENTS = 10  # student01-10 also take the second unit
STUDENT_COUNT = 20
STUDENT_PASSWORD = "student-demo"
# CR-05: the pre-loaded list of numbers that may sign up (synthetic; none is claimed). Students: (number, unit codes
# they are enrolled in on sign-up). Intake S/J/M + year, programme code (B23 = BSc Computer Science), student number.
REGISTRATION_STUDENTS = [
    ("S24B23/006", (DB_UNIT[0], WEB_UNIT[0])),
    ("S24B23/007", (DB_UNIT[0], WEB_UNIT[0])),
    ("J25B21/012", (DB_UNIT[0],)),
    ("M24B24/031", (DB_UNIT[0],)),
    ("S25D11/003", (WEB_UNIT[0],)),
    ("J25D11/004", (WEB_UNIT[0],)),
]
REGISTRATION_STAFF = ["STAFF/014", "STAFF/021"]
EAT = timedelta(hours=3)  # East Africa Time, UTC+3 (DM-8)

TOPICS = {
    1: "Introduction to databases · Relational model",
    2: "Entity–relationship modelling",
    3: "SQL: SELECT, WHERE, ORDER BY",
    4: "Joins and aggregation",
    5: "Normalisation (1NF–3NF)",
    6: "Transactions and concurrency",
}

# (key, week, type, marks, body, answer); MCQ answer = list of (option text, is_correct); numeric = (value, tolerance)
QUESTIONS = [
    ("w1-tf-case", 1, "true_false", 1, "SQL keywords are case-sensitive.", "false"),
    ("w1-relation", 1, "exact_text", 2, "What does a relation contain? (one word)", "Tuples"),
    ("w1-dbms", 1, "mcq", 1, "Which of these is a database management system?",
     [("SQLite", True), ("HTML", False), ("CSS", False), ("HTTP", False)]),
    ("w2-diamond", 2, "mcq", 1, "In an ER diagram, what does a diamond show?",
     [("An entity", False), ("A relationship", True), ("An attribute", False), ("A key", False)]),
    ("w2-weak", 2, "true_false", 1, "A weak entity has a primary key of its own.", "false"),
    ("w2-fk", 2, "exact_text", 2, "Name the key that refers to the primary key of another table.", "Foreign key"),
    ("w3-where", 3, "mcq", 2, "Which clause filters rows?",
     [("SELECT", False), ("WHERE", True), ("ORDER BY", False), ("FROM", False)]),
    ("w3-drop", 3, "exact_text", 2, "Name the command that removes a table.", "DROP TABLE"),
    ("w3-rows", 3, "numeric", 2,
     "Table t has 12 rows, and 5 of them have city = 'Kampala'. How many rows does "
     "SELECT * FROM t WHERE city <> 'Kampala' return? (No row has a NULL city.)", ("7", "0")),
    ("w3-order", 3, "true_false", 1, "ORDER BY sorts in ascending order unless told otherwise.", "true"),
    ("w4-left", 4, "mcq", 2, "Which join keeps every row of the left table?",
     [("INNER JOIN", False), ("LEFT JOIN", True), ("CROSS JOIN", False), ("NATURAL JOIN", False)]),
    ("w4-avg", 4, "numeric", 2, "What is AVG over the values 2, 3 and 3? Give two decimal places.", ("2.67", "0.01")),
    ("w4-having", 4, "exact_text", 1, "Which clause filters groups after GROUP BY?", "HAVING"),
    ("w5-3nf", 5, "true_false", 1, "A table in third normal form is also in second normal form.", "true"),
    ("w5-1nf", 5, "mcq", 1, "Which normal form removes repeating groups?",
     [("1NF", True), ("2NF", False), ("3NF", False), ("BCNF", False)]),
    ("w6-atomic", 6, "exact_text", 2, "Name the ACID property that makes a transaction all or nothing.", "Atomicity"),
    ("w6-rollback", 6, "numeric", 1,
     "A transaction updates 3 rows and then rolls back. How many rows stay changed?", ("0", "0")),
]

# (type, title, status, topic weeks, question keys, opens (day offset, EAT time), deadline (day offset, EAT time), author)
# author: 1 = lecturer01, 2 = lecturer02 (the databases unit has both)
ASSESSMENTS = [
    ("test", "Week 3 quiz: SQL basics", "published", [1, 3],
     ["w3-where", "w1-tf-case", "w3-drop", "w3-rows", "w1-relation"], (-1, time(8, 0)), (2, time(17, 0)), 1),
    ("assignment", "Assignment 1: ER design", "published", [2],
     ["w2-diamond", "w2-weak", "w2-fk"], (-1, time(8, 0)), (4, time(23, 59)), 2),
    ("exam", "Mid-semester exam", "draft", [1, 2, 3, 4, 5],
     ["w1-dbms", "w2-fk", "w3-order", "w4-left", "w4-avg", "w4-having", "w5-3nf", "w5-1nf"],
     (7, time(9, 0)), (7, time(11, 0)), 1),
]

# The second unit: (key, week, type, marks, body, answer) like QUESTIONS, and its own topics and assessment.
WEB_TOPICS = {1: "How the web works", 2: "HTML and CSS", 3: "Forms and HTTP methods"}
WEB_QUESTIONS = [
    ("web1-http", 1, "mcq", 1, "Which protocol carries web pages?",
     [("HTTP", True), ("SMTP", False), ("FTP", False)]),
    ("web2-css", 2, "exact_text", 2, "Which language styles a web page?", "CSS"),
    ("web3-post", 3, "true_false", 1, "A form that changes data should use the POST method.", "true"),
    ("web3-codes", 3, "numeric", 2, "What status code means page not found?", ("404", "0")),
]
WEB_ASSESSMENTS = [
    ("test", "Web basics check", "published", [1, 2, 3], ["web1-http", "web2-css", "web3-post", "web3-codes"],
     (-1, time(8, 0)), (3, time(17, 0)), 1),
]


def eat_to_utc(day: date, at: time) -> datetime:
    return datetime.combine(day, at) - EAT


def has_data() -> bool:
    return db.session.query(User.id).first() is not None


def add_unit_content(unit, lecturers, today, topic_titles, question_rows, assessment_rows) -> tuple[int, int, int]:
    """Topics, questions and assessments of one unit. `lecturers` maps the author numbers to users."""
    topics = {week: Topic(course_unit=unit, week=week, title=title) for week, title in topic_titles.items()}
    db.session.add_all(topics.values())
    questions = {}
    for key, week, qtype, marks, body, answer in question_rows:
        q = Question(topic=topics[week], author=lecturers[1], type=qtype, body=body, marks=marks)
        if qtype == "mcq":
            q.options = [Option(position=i, text=text, is_correct=ok) for i, (text, ok) in enumerate(answer, 1)]
        elif qtype == "numeric":
            q.correct_answer, q.tolerance = answer[0], Decimal(answer[1])
        else:
            q.correct_answer = answer
        questions[key] = q
    db.session.add_all(questions.values())
    db.session.flush()  # option ids exist from here on; MCQ guide entries need them

    for atype, title, status, weeks, keys, opens, deadline, author in assessment_rows:
        a = Assessment(course_unit=unit, author=lecturers[author], type=atype, title=title, status=status,
                       opens_at=eat_to_utc(today + timedelta(days=opens[0]), opens[1]),
                       deadline=eat_to_utc(today + timedelta(days=deadline[0]), deadline[1]),
                       topics=[topics[w] for w in weeks])
        a.items = [AssessmentQuestion(question=questions[k], position=i) for i, k in enumerate(keys, 1)]
        db.session.add(a)
        if status == "published":
            db.session.flush()
            build_guide(a)
    return len(topics), len(questions), len(assessment_rows)


def seed(today: date | None = None) -> dict[str, int]:
    """Fill an empty database. Returns row counts. Raises if users already exist."""
    if has_data():
        raise RuntimeError("database already has data; reset it first")
    today = today or (utcnow() + EAT).date()

    lecturers = {}
    for number, (username, name, password) in ((1, LECTURER), (2, LECTURER_2)):
        lecturers[number] = User(username=username, display_name=name, role="lecturer")
        lecturers[number].set_password(password)
    students = []
    for n in range(1, STUDENT_COUNT + 1):
        s = User(username=f"student{n:02d}", display_name=f"Student {n:02d}", role="student")
        s.set_password(STUDENT_PASSWORD)
        students.append(s)
    db.session.add_all([*lecturers.values(), *students])

    # CR-03: lecturer01 teaches both units, lecturer02 only databases; every student takes databases
    databases = CourseUnit(code=DB_UNIT[0], name=DB_UNIT[1], lecturers=[lecturers[1], lecturers[2]], students=students)
    web = CourseUnit(code=WEB_UNIT[0], name=WEB_UNIT[1], lecturers=[lecturers[1]], students=students[:WEB_STUDENTS])
    db.session.add_all([databases, web])

    by_code = {DB_UNIT[0]: databases, WEB_UNIT[0]: web}
    db.session.add_all(
        [RegistrationNumber(number=n, role="student", units=[by_code[c] for c in codes])
         for n, codes in REGISTRATION_STUDENTS]
        + [RegistrationNumber(number=n, role="lecturer") for n in REGISTRATION_STAFF])

    t1, q1, a1 = add_unit_content(databases, lecturers, today, TOPICS, QUESTIONS, ASSESSMENTS)
    t2, q2, a2 = add_unit_content(web, lecturers, today, WEB_TOPICS, WEB_QUESTIONS, WEB_ASSESSMENTS)

    db.session.commit()
    return {
        "users": db.session.query(User).count(),
        "units": 2,
        "registration numbers": len(REGISTRATION_STUDENTS) + len(REGISTRATION_STAFF),
        "topics": t1 + t2,
        "questions": q1 + q2,
        "assessments": a1 + a2,
        "guides": db.session.query(MarkingGuide).count(),
    }
