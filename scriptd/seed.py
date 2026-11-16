"""Synthetic seed data (NFR-02: no real student data, risk R10).

One course (A-04), "Introduction to Databases", the course the wireframes show: 1 lecturer, 20 students, 6 weekly
topics, 17 questions covering all four types, and the three assessments on the lecturer home wireframe.

Content is fixed; only the assessment dates move, relative to the day the seed runs, so the demo always has one
open test, one open assignment and one draft exam. Submissions are not seeded: they need the marking engine (T22),
and the hand-marked set for the accuracy test comes in T25.
"""
from datetime import date, datetime, time, timedelta
from decimal import Decimal

from .extensions import db
from .models import (Assessment, AssessmentQuestion, GuideEntry, MarkingGuide, Option, Question, Topic, User,
                     utcnow)

LECTURER = ("lecturer01", "Demo Lecturer", "lecturer-demo")
STUDENT_COUNT = 20
STUDENT_PASSWORD = "student-demo"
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

# (type, title, status, topic weeks, question keys, opens (day offset, EAT time), deadline (day offset, EAT time))
ASSESSMENTS = [
    ("test", "Week 3 quiz: SQL basics", "published", [1, 3],
     ["w3-where", "w1-tf-case", "w3-drop", "w3-rows", "w1-relation"], (-1, time(8, 0)), (2, time(17, 0))),
    ("assignment", "Assignment 1: ER design", "published", [2],
     ["w2-diamond", "w2-weak", "w2-fk"], (-1, time(8, 0)), (4, time(23, 59))),
    ("exam", "Mid-semester exam", "draft", [1, 2, 3, 4, 5],
     ["w1-dbms", "w2-fk", "w3-order", "w4-left", "w4-avg", "w4-having", "w5-3nf", "w5-1nf"],
     (7, time(9, 0)), (7, time(11, 0))),
]


def eat_to_utc(day: date, at: time) -> datetime:
    return datetime.combine(day, at) - EAT


def has_data() -> bool:
    return db.session.query(User.id).first() is not None


def build_guide(assessment: Assessment) -> MarkingGuide:
    """Copy each question's answer, tolerance and marks into the assessment's guide (DM-4, integrity rule 2)."""
    guide = MarkingGuide(version=1, updated_at=utcnow())
    assessment.guide = guide  # set from the assessment side: SQLAlchemy 2 does not cascade through backrefs
    for q in assessment.questions:
        guide.entries.append(GuideEntry(question=q, correct_answer=q.guide_answer(), tolerance=q.tolerance,
                                        marks=q.marks))
    return guide


def seed(today: date | None = None) -> dict[str, int]:
    """Fill an empty database. Returns row counts. Raises if users already exist."""
    if has_data():
        raise RuntimeError("database already has data; reset it first")
    today = today or (utcnow() + EAT).date()

    lecturer = User(username=LECTURER[0], display_name=LECTURER[1], role="lecturer")
    lecturer.set_password(LECTURER[2])
    db.session.add(lecturer)
    for n in range(1, STUDENT_COUNT + 1):
        s = User(username=f"student{n:02d}", display_name=f"Student {n:02d}", role="student")
        s.set_password(STUDENT_PASSWORD)
        db.session.add(s)

    topics = {week: Topic(week=week, title=title) for week, title in TOPICS.items()}
    db.session.add_all(topics.values())

    questions = {}
    for key, week, qtype, marks, body, answer in QUESTIONS:
        q = Question(topic=topics[week], author=lecturer, type=qtype, body=body, marks=marks)
        if qtype == "mcq":
            q.options = [Option(position=i, text=text, is_correct=ok) for i, (text, ok) in enumerate(answer, 1)]
        elif qtype == "numeric":
            q.correct_answer, q.tolerance = answer[0], Decimal(answer[1])
        else:
            q.correct_answer = answer
        questions[key] = q
    db.session.add_all(questions.values())
    db.session.flush()  # option ids exist from here on; MCQ guide entries need them

    for atype, title, status, weeks, keys, opens, deadline in ASSESSMENTS:
        a = Assessment(author=lecturer, type=atype, title=title, status=status,
                       opens_at=eat_to_utc(today + timedelta(days=opens[0]), opens[1]),
                       deadline=eat_to_utc(today + timedelta(days=deadline[0]), deadline[1]),
                       topics=[topics[w] for w in weeks])
        a.items = [AssessmentQuestion(question=questions[k], position=i) for i, k in enumerate(keys, 1)]
        db.session.add(a)
        if status == "published":
            db.session.flush()
            build_guide(a)

    db.session.commit()
    return {
        "users": db.session.query(User).count(),
        "topics": len(topics),
        "questions": len(questions),
        "assessments": len(ASSESSMENTS),
        "guides": db.session.query(MarkingGuide).count(),
    }
