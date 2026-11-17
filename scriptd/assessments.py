"""T18: assessment builder (US-05): a test, assignment or exam from topics and questions.

A draft can be saved and changed. Publishing locks the topics and questions (integrity rule 1) and creates the
marking guide (DM-4); students see an assessment only once it is published.
"""
from datetime import datetime, timedelta

from flask import abort, flash, g, redirect, render_template, request, url_for
from flask_login import current_user

from .extensions import db
from .questions import TYPE_LABELS as QUESTION_TYPE_NAMES
from .models import ASSESSMENT_TYPES, Assessment, AssessmentQuestion, Question, Topic, build_guide, utcnow
from .scoping import in_unit
from .views import lecturer

EAT = timedelta(hours=3)  # DM-8: stored in UTC, typed and shown in East Africa Time
TITLE_MAX = 150
TYPE_LABELS = {"test": "Test", "assignment": "Assignment", "exam": "Exam"}
INPUT_FORMATS = ("%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M")  # <input type="datetime-local"> and a typed fallback


def parse_eat(text: str) -> datetime | None:
    """A date and time typed in EAT, as naive UTC (None when it cannot be read)."""
    for fmt in INPUT_FORMATS:
        try:
            return datetime.strptime(text.strip(), fmt) - EAT
        except ValueError:
            continue
    return None


def eat_input(utc: datetime) -> str:
    return (utc + EAT).strftime("%Y-%m-%dT%H:%M")


def eat_label(utc: datetime) -> str:
    return (utc + EAT).strftime("%a %d %b, %H:%M")


def init_app(app) -> None:
    app.jinja_env.filters["eat"] = eat_label


def int_ids(raw: list[str]) -> list[int]:
    return sorted({int(x) for x in raw if x.isdigit()})


def read_form(form, topic_ids: set[int]) -> tuple[dict, dict]:
    """Checks that hold for every save. Returns (values for the page, errors by field)."""
    values = {
        "type": form.get("type", ""),
        "title": " ".join(form.get("title", "").split()),
        "opens": form.get("opens", "").strip(),
        "deadline": form.get("deadline", "").strip(),
        "topics": [str(i) for i in int_ids(form.getlist("topics")) if i in topic_ids],
        "questions": [str(i) for i in int_ids(form.getlist("questions"))],
    }
    errors = {}
    if values["type"] not in ASSESSMENT_TYPES:
        errors["type"] = "Choose test, assignment or exam."
    if not values["title"]:
        errors["title"] = "Write a title."
    elif len(values["title"]) > TITLE_MAX:
        errors["title"] = f"Keep the title to {TITLE_MAX} characters (this one has {len(values['title'])})."
    opens, deadline = parse_eat(values["opens"]), parse_eat(values["deadline"])
    if opens is None:
        errors["opens"] = "Give the opening date and time."
    if deadline is None:
        errors["deadline"] = "Give the deadline date and time."
    elif opens is not None and deadline <= opens:
        errors["deadline"] = "The deadline must be after the opening time."
    if not values["topics"]:
        errors["topics"] = "Choose at least one topic."
    return values, errors


def offered_questions(topic_ids: list[int]) -> list[Question]:
    """US-05 AC2: only questions from the chosen topics."""
    if not topic_ids:
        return []
    return (db.session.query(Question).join(Topic).filter(Question.topic_id.in_(topic_ids))
            .order_by(Topic.week, Question.id).all())


def builder_page(assessment=None, values=None, errors=None, status=200):
    topics = db.session.query(Topic).filter_by(course_unit_id=g.unit.id).order_by(Topic.week, Topic.id).all()
    if values is None:
        values = ({"type": assessment.type, "title": assessment.title, "opens": eat_input(assessment.opens_at),
                   "deadline": eat_input(assessment.deadline), "topics": [str(t.id) for t in assessment.topics],
                   "questions": [str(q.id) for q in assessment.questions]}
                  if assessment else {"type": "test", "title": "", "opens": "", "deadline": "", "topics": [],
                                      "questions": []})
    offered = offered_questions([int(t) for t in values["topics"]])
    return render_template("lecturer/builder.html", assessment=assessment, values=values, errors=errors or {},
                           topics=topics, offered=offered, type_labels=TYPE_LABELS, type_names=QUESTION_TYPE_NAMES,
                           title_max=TITLE_MAX), status


@lecturer.get("/assessments")
def assessments():
    rows = db.session.query(Assessment).filter_by(course_unit_id=g.unit.id).order_by(Assessment.opens_at.desc(), Assessment.id.desc()).all()
    return render_template("lecturer/assessments.html", rows=rows, type_labels=TYPE_LABELS)


@lecturer.get("/assessments/new")
def new_assessment():
    return builder_page()


@lecturer.get("/assessments/<int:assessment_id>")
def view_assessment(assessment_id):
    return builder_page(in_unit(Assessment, assessment_id))


def handle_builder(assessment: Assessment | None):
    """One handler for a new and an existing draft: 'show' re-lists the questions, 'save' stores a draft, 'publish'
    stores it, checks it is ready, locks it and creates the marking guide."""
    if assessment is not None and assessment.created_by != current_user.id:
        abort(403)  # a unit's lecturers share its questions, but each changes only their own assessments
    if assessment is not None and assessment.status == "published":
        abort(400, "This assessment is published, so its topics and questions are locked.")
    action = request.form.get("action", "save")
    topic_ids = {t.id for t in db.session.query(Topic.id).filter_by(course_unit_id=g.unit.id)}
    values, errors = read_form(request.form, topic_ids)
    if action == "show":
        return builder_page(assessment, values)  # re-list the questions for the topics chosen; nothing is saved
    chosen = [int(i) for i in values["questions"]]
    allowed = {q.id: q for q in offered_questions([int(t) for t in values["topics"]])}
    if any(i not in allowed for i in chosen):
        errors["questions"] = "Pick questions only from the chosen topics."
    elif action == "publish":
        if not chosen:
            errors["questions"] = "Pick at least one question before publishing."
        elif any(allowed[i].guide_answer() is None for i in chosen):
            errors["questions"] = "A chosen question has no single correct answer. Fix it in the question bank."
        elif "deadline" not in errors and parse_eat(values["deadline"]) <= utcnow():
            errors["deadline"] = "The deadline has already passed."
    if errors:
        return builder_page(assessment, values, errors, status=400)

    if assessment is None:
        assessment = Assessment(course_unit_id=g.unit.id, created_by=current_user.id, status="draft")
        db.session.add(assessment)
    assessment.type, assessment.title = values["type"], values["title"]
    assessment.opens_at, assessment.deadline = parse_eat(values["opens"]), parse_eat(values["deadline"])
    assessment.topics = [db.session.get(Topic, int(t)) for t in values["topics"]]
    assessment.items.clear()
    db.session.flush()  # remove the old rows before the new ones go in (same keys, new positions)
    by_order = sorted(chosen, key=list(allowed).index)
    assessment.items = [AssessmentQuestion(question=allowed[i], position=n) for n, i in enumerate(by_order, 1)]
    if action == "publish":
        assessment.status = "published"
        db.session.flush()
        build_guide(assessment)
    db.session.commit()
    if action == "publish":
        flash(f"Published “{assessment.title}”: {assessment.total_marks} marks. Its questions are now locked.")
    else:
        flash(f"Saved the draft “{assessment.title}”: {assessment.total_marks} marks.")
    return redirect(url_for("lecturer.assessments"))


@lecturer.post("/assessments/new")
def create_assessment():
    return handle_builder(None)


@lecturer.post("/assessments/<int:assessment_id>")
def update_assessment(assessment_id):
    return handle_builder(in_unit(Assessment, assessment_id))
