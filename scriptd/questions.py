"""T17: question bank tagged by topic (US-04). Four question types; every check runs on the server (US-14 AC1)."""
import re
from decimal import Decimal, InvalidOperation

from flask import flash, g, redirect, render_template, request, url_for
from markupsafe import Markup, escape
from flask_login import current_user

from .extensions import db
from .models import QUESTION_TYPES, Option, Question, Topic
from .scoping import parse_uint
from .views import lecturer

TYPE_LABELS = {"mcq": "Multiple choice", "true_false": "True / false", "exact_text": "Exact text",
               "numeric": "Numeric ± tolerance"}
BODY_MAX, OPTION_MAX, ANSWER_MAX, MARKS_MAX = 500, 255, 255, 100
MIN_OPTIONS, MAX_OPTIONS = 2, 6


_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<![*])\*(?![*\s])(.+?)(?<![*\s])\*(?![*])")


def rich(text) -> Markup:
    """**bold** and *italic* in question text. The text is HTML-escaped first, so nothing else can get through."""
    html = str(escape(text or ""))
    return Markup(_ITALIC.sub(r"<em>\1</em>", _BOLD.sub(r"<strong>\1</strong>", html)))


def clean(text: str) -> str:
    return " ".join(text.split())


def parse_decimal(text: str) -> Decimal | None:
    """A plain number as the marking engine reads it (design 2.2): sign, digits, one point. None when it is not one."""
    text = text.strip()
    body = text[1:] if text[:1] in "+-" else text
    if not body or body.count(".") > 1 or not body.replace(".", "").isdigit() or not body.isascii():
        return None
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def read_question_form(form, topic_ids: set[int]) -> tuple[dict, dict]:
    """Returns (values for the page, errors by field). Values hold what the lecturer typed."""
    values = {
        "type": form.get("type", ""),
        "body": clean(form.get("body", "")),
        "topic": form.get("topic", "").strip(),
        "marks": form.get("marks", "").strip(),
        "options": [clean(form.get(f"option{i}", "")) for i in range(1, MAX_OPTIONS + 1)],
        "correct": form.get("correct", "").strip(),
        "tf": form.get("tf", "").strip(),
        "text_answer": clean(form.get("text_answer", "")),
        "number": form.get("number", "").strip(),
        "tolerance": form.get("tolerance", "").strip(),
    }
    errors = {}
    qtype = values["type"]
    if qtype not in QUESTION_TYPES:
        errors["type"] = "Choose a question type."
    if not values["body"]:
        errors["body"] = "Write the question."
    elif len(values["body"]) > BODY_MAX:
        errors["body"] = f"Keep the question to {BODY_MAX} characters (this one has {len(values['body'])})."
    if parse_uint(values["topic"]) not in topic_ids:
        errors["topic"] = "Choose the topic this question belongs to."
    if not 1 <= (parse_uint(values["marks"]) or 0) <= MARKS_MAX:
        errors["marks"] = f"Marks must be a whole number from 1 to {MARKS_MAX}."

    if qtype == "mcq":
        filled = [i for i, text in enumerate(values["options"], 1) if text]
        if len(filled) < MIN_OPTIONS:
            errors["options"] = f"Give at least {MIN_OPTIONS} options."
        elif any(len(values["options"][i - 1]) > OPTION_MAX for i in filled):
            errors["options"] = f"Keep each option to {OPTION_MAX} characters."
        elif parse_uint(values["correct"]) not in filled:
            errors["options"] = "Mark exactly one of the options as correct."
    elif qtype == "true_false":
        if values["tf"] not in ("true", "false"):
            errors["tf"] = "Choose true or false."
    elif qtype == "exact_text":
        if not values["text_answer"]:
            errors["text_answer"] = "Write the correct answer."
        elif len(values["text_answer"]) > ANSWER_MAX:
            errors["text_answer"] = f"Keep the answer to {ANSWER_MAX} characters."
    elif qtype == "numeric":
        if parse_decimal(values["number"]) is None or len(values["number"]) > ANSWER_MAX:
            errors["number"] = "The answer must be a number, such as 7, -3 or 2.67 (at most 255 characters)."
        if values["tolerance"]:
            tolerance = parse_decimal(values["tolerance"])
            if tolerance is None or tolerance < 0 or len(values["tolerance"]) > ANSWER_MAX:
                errors["tolerance"] = "The tolerance must be a number that is 0 or more."
    return values, errors


def build_question(values: dict) -> Question:
    q = Question(topic_id=int(values["topic"]), created_by=current_user.id, type=values["type"],
                 body=values["body"], marks=int(values["marks"]))
    if q.type == "mcq":
        correct = int(values["correct"])
        texts = [(i, text) for i, text in enumerate(values["options"], 1) if text]
        q.options = [Option(position=n, text=text, is_correct=i == correct) for n, (i, text) in enumerate(texts, 1)]
    elif q.type == "true_false":
        q.correct_answer = values["tf"]
    elif q.type == "exact_text":
        q.correct_answer = values["text_answer"]
    else:
        q.correct_answer = str(parse_decimal(values["number"]))
        q.tolerance = parse_decimal(values["tolerance"] or "0")
    return q


EMPTY = {"type": "mcq", "body": "", "topic": "", "marks": "1", "options": [""] * MAX_OPTIONS, "correct": "",
         "tf": "", "text_answer": "", "number": "", "tolerance": ""}


def questions_page(values=None, errors=None, status=200):
    topics = db.session.query(Topic).filter_by(course_unit_id=g.unit.id).order_by(Topic.week, Topic.id).all()
    query = db.session.query(Question).join(Topic).filter(Topic.course_unit_id == g.unit.id).order_by(Topic.week, Question.id)
    topic_filter, type_filter = request.args.get("topic", ""), request.args.get("type", "")
    if parse_uint(topic_filter) is not None:
        query = query.filter(Question.topic_id == parse_uint(topic_filter))
    if type_filter in QUESTION_TYPES:
        query = query.filter(Question.type == type_filter)
    return render_template("lecturer/questions.html", questions=query.all(), topics=topics, labels=TYPE_LABELS,
                           values=values or EMPTY, errors=errors or {}, topic_filter=topic_filter,
                           type_filter=type_filter, body_max=BODY_MAX, max_options=MAX_OPTIONS), status


@lecturer.get("/questions")
def questions():
    return questions_page()


@lecturer.post("/questions")
def add_question():
    topic_ids = {t.id for t in db.session.query(Topic.id).filter_by(course_unit_id=g.unit.id)}
    values, errors = read_question_form(request.form, topic_ids)
    if errors:
        return questions_page(values, errors, status=400)
    db.session.add(build_question(values))
    db.session.commit()
    flash(f"Added a {TYPE_LABELS[values['type']].lower()} question.")
    return redirect(url_for("lecturer.questions"))
