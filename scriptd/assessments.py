"""T18: assessment builder (US-05): a test, assignment or exam from topics and questions.

A draft can be saved and changed. Publishing locks the topics and questions (integrity rule 1) and creates the
marking guide (DM-4); students see an assessment only once it is published.
"""
from datetime import datetime, timedelta

from flask import abort, flash, g, redirect, render_template, request, url_for
from flask_login import current_user

from .extensions import db
from .questions import MARKS_MAX, TYPE_LABELS as QUESTION_TYPE_NAMES, parse_decimal
from .models import (
    ASSESSMENT_TYPES,
    Assessment,
    AssessmentQuestion,
    GuideEntry,
    Question,
    Topic,
    build_guide,
    utcnow, Answer, Submission,
)
from .marking import mark_answer
from .scoping import in_unit, parse_uint
from .views import lecturer

EAT = timedelta(hours=3)  # DM-8: stored in UTC, typed and shown in East Africa Time
TITLE_MAX = 150
YEAR_MIN, YEAR_MAX = 2000, 2100  # a typed year of 0001 or 9999 would overflow the EAT conversion
TYPE_LABELS = {"test": "Test", "assignment": "Assignment", "exam": "Exam"}
INPUT_FORMATS = ("%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M")  # <input type="datetime-local"> and a typed fallback


def parse_eat(text: str) -> datetime | None:
    """A date and time typed in EAT, as naive UTC (None when it cannot be read)."""
    for fmt in INPUT_FORMATS:
        try:
            parsed = datetime.strptime(text.strip(), fmt)
        except ValueError:
            continue
        if not YEAR_MIN <= parsed.year <= YEAR_MAX:  # also keeps "+ 3 hours" inside what datetime can hold
            return None
        return parsed - EAT
    return None


def eat_input(utc: datetime) -> str:
    return (utc + EAT).strftime("%Y-%m-%dT%H:%M")


def eat_label(utc: datetime) -> str:
    return (utc + EAT).strftime("%a %d %b, %H:%M")


def init_app(app) -> None:
    app.jinja_env.filters["eat"] = eat_label


def int_ids(raw: list[str]) -> list[int]:
    return sorted({n for n in map(parse_uint, raw) if n is not None})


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
        errors["deadline"] = "Closing time must be later than opening time."
    if not values["topics"]:
        errors["topics"] = "Choose at least one topic."
    if any(parse_uint(x) is None for x in form.getlist("questions")):  # a made-up id is a refusal, not a skipped box
        errors["questions"] = "Pick questions only from the chosen topics."
    return values, errors


def offered_questions(topic_ids: list[int]) -> list[Question]:
    """US-05 AC2: only questions from the chosen topics."""
    if not topic_ids:
        return []
    return (db.session.query(Question).join(Topic).filter(Question.topic_id.in_(topic_ids))
            .order_by(Topic.week, Question.id).all())


def incomplete_guide_questions(questions: list[Question]) -> list[Question]:
    """
        Return questions whose answers cannot form complete guide entries.
    """
    incomplete = []

    for question in questions:
        if question.type == "mcq":
            # guide_answer() returns None exactly option is correct.
            if question.guide_answer() is None:
                incomplete.append(question)

        elif question.type == "numeric":
            # Numeric answers must be valid plain numbers.
            if parse_decimal((question.correct_answer or "")) is None:
                incomplete.append(question)

        elif question.type in ("true_false", "exact_text"):
            if not question.correct_answer or not question.correct_answer.strip():
                incomplete.append(question)

    return incomplete


def remark_assessment(assessment):
    """
        Re-mark every answer using the assessment's current guide.
        Manual overrides are preserved. The automatic mark and guide version are always refreshed.
    """
    if assessment.guide is None:
        return None

    for submission in assessment.submissions:
        for answer in submission.answers:
            entry = assessment.guide.entry_for(answer.question_id)

            if entry is None:
                continue

            answer.auto_marks = mark_answer(
                answer.question.type,
                answer.response,
                entry
            )
            answer.guide_version = assessment.guide.version

        submission.recompute_total()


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


def guide_page(assessment, errors=None, status=200):
    return render_template(
        "lecturer/guide.html",
        assessment=assessment,
        guide=assessment.guide,
        errors=errors or {},
    ), status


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
        else:
            selected_questions = [allowed[i] for i in chosen]
            incomplete = incomplete_guide_questions(selected_questions)

            if incomplete:
                names = "; ".join(
                    f"“{question.body}” has no complete correct answer"
                    for question in incomplete
                )
                errors["questions"] = (
                    f"Complete the marking guide before publishing: {names}."
                )

        if "deadline" not in errors and parse_eat(values["deadline"]) <= utcnow():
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


@lecturer.get("/assessments/<int:assessment_id>/guide")
def view_guide(assessment_id):
    assessment = in_unit(Assessment, assessment_id)

    if assessment.guide is None:
        abort(404)

    return guide_page(assessment)


@lecturer.post("/assessments/<int:assessment_id>/guide/<int:entry_id>")
def correct_guide_entry(assessment_id, entry_id):
    assessment = in_unit(Assessment, assessment_id)

    entry = db.session.get(GuideEntry, entry_id)
    if entry is None or entry.guide.assessment_id != assessment.id:
        abort(404)

    question = entry.question
    correct_answer = request.form.get("correct_answer", "").strip()
    tolerance_text = request.form.get("tolerance", "").strip()
    marks_text = request.form.get("marks", "").strip()

    errors = {}

    marks = parse_uint(marks_text) or 0
    if not 1 <= marks <= MARKS_MAX:
        errors["marks"] = f"Marks must be a whole number from 1 to {MARKS_MAX}."

    if question.type == "mcq":
        valid_options = {str(option.id) for option in question.options}
        if correct_answer not in valid_options:
            errors["correct_answer"] = (
                "Choose an option belonging to this question."
            )

    elif question.type == "true_false":
        if correct_answer not in {"true", "false"}:
            errors["correct_answer"] = "Choose true or false."

    elif question.type == "exact_text":
        if not correct_answer:
            errors["correct_answer"] = "Write the correct answer."
        elif len(correct_answer) > 255:
            errors["correct_answer"] = (
                "Keep the answer to 255 characters."
            )

    elif question.type == "numeric":
        if parse_decimal(correct_answer) is None or len(correct_answer) > 255:
            errors["correct_answer"] = (
                "The answer must be a plain number of at most 255 characters."
            )

    if question.type == "numeric":
        if tolerance_text:
            tolerance = parse_decimal(tolerance_text)
            if tolerance is None or tolerance < 0 or len(tolerance_text) > 255:
                errors["tolerance"] = (
                    "Tolerance must be a non-negative number."
                )
        else:
            tolerance = parse_decimal("0")
    else:
        if tolerance_text:
            errors["tolerance"] = (
                "Tolerance is only allowed for numeric questions."
            )
        tolerance = None

    if errors:
        return guide_page(
            assessment,
            errors={entry.id: "; ".join(errors.values())},
            status=400,
        )

    entry.correct_answer = correct_answer
    entry.tolerance = tolerance
    entry.marks = marks
    entry.guide.version += 1
    entry.guide.updated_at = utcnow()
    remark_assessment(assessment) #Re-mark every submission against the corrected guide

    db.session.commit()

    return redirect(
        url_for("lecturer.view_guide", assessment_id=assessment.id)
    )
