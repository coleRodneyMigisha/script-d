"""Pages. Each role has its own blueprint; auth.role_required guards the whole blueprint (US-02).

Lecturer pages live under /lecturer/ and student pages under /student/. T16 onwards add their pages to these
blueprints and to the TABS lists, which drive the index tabs on the sheet. The lecturer's home and unit choice are in
units.py; every other lecturer page works on the unit chosen there (g.unit, CR-03).
"""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from flask_login import current_user
from sqlalchemy import func

from .auth import home_url, role_required
from .extensions import db
from .models import Question, Topic, assessment_topic
from .scoping import in_unit, parse_uint

main = Blueprint("main", __name__)
lecturer = Blueprint("lecturer", __name__, url_prefix="/lecturer")
student = Blueprint("student", __name__, url_prefix="/student")
lecturer.before_request(role_required("lecturer"))
student.before_request(role_required("student"))

TABS = {
    "lecturer": [("lecturer.home", "Home"), ("lecturer.topics", "Topics"),
                 ("lecturer.questions", "Questions"),
                 ("lecturer.assessments", "Assessments")],
    "student": [("student.home", "Home")],
}


@main.get("/")
def index():
    return redirect(home_url(current_user))


# ---------------------------------------------------------------- T16: course content, topics per week (US-03)
WEEKS = range(1, 16)
TITLE_MAX = 100


def read_topic_form(form) -> tuple[dict, dict]:
    """Server-side checks for the topic form (US-03 AC1, US-14 AC1). Returns (values, errors by field)."""
    values = {"week": form.get("week", "").strip(), "title": " ".join(form.get("title", "").split())}
    errors = {}
    if parse_uint(values["week"]) not in WEEKS:
        errors["week"] = "Choose a week from 1 to 15."
    if not values["title"]:
        errors["title"] = "Write the topic."
    elif len(values["title"]) > TITLE_MAX:
        errors["title"] = f"Keep the topic to {TITLE_MAX} characters (this one has {len(values['title'])})."
    return values, errors


def topics_page(form_values=None, errors=None, editing=None, status=200):
    usage = dict(db.session.query(Question.topic_id, func.count(Question.id)).group_by(Question.topic_id).all())
    by_week = {}
    for t in db.session.query(Topic).filter_by(course_unit_id=g.unit.id).order_by(Topic.week, Topic.id):
        by_week.setdefault(t.week, []).append(t)
    if form_values is None:
        form_values = {"week": str(editing.week), "title": editing.title} if editing else {"week": "", "title": ""}
    return render_template("lecturer/topics.html", by_week=by_week, usage=usage, values=form_values,
                           errors=errors or {}, editing=editing, weeks=WEEKS, title_max=TITLE_MAX), status


@lecturer.get("/topics")
def topics():
    editing = None
    if request.args.get("edit", "").strip():
        editing = in_unit(Topic, parse_uint(request.args["edit"]) or 0)  # junk or 0 is "no such topic": 404
    return topics_page(editing=editing)


@lecturer.post("/topics")
def add_topic():
    values, errors = read_topic_form(request.form)
    if errors:
        return topics_page(values, errors, status=400)
    db.session.add(Topic(course_unit_id=g.unit.id, week=int(values["week"]), title=values["title"]))
    db.session.commit()
    flash(f"Added to week {values['week']}: {values['title']}")
    return redirect(url_for("lecturer.topics"))


@lecturer.post("/topics/<int:topic_id>")
def edit_topic(topic_id):
    topic = in_unit(Topic, topic_id)
    values, errors = read_topic_form(request.form)
    if errors:
        return topics_page(values, errors, editing=topic, status=400)
    topic.week, topic.title = int(values["week"]), values["title"]
    db.session.commit()
    flash(f"Saved week {topic.week}: {topic.title}")
    return redirect(url_for("lecturer.topics"))


@lecturer.post("/topics/<int:topic_id>/delete")
def delete_topic(topic_id):
    """US-03 AC3: refuse to delete a topic that a question (or an assessment) uses, and say why."""
    topic = in_unit(Topic, topic_id)
    n_questions = db.session.query(Question).filter_by(topic_id=topic.id).count()
    n_assessments = db.session.query(assessment_topic).filter_by(topic_id=topic.id).count()
    if n_questions or n_assessments:
        uses = []
        if n_questions:
            uses.append(f"{n_questions} question{'s' if n_questions != 1 else ''}")
        if n_assessments:
            uses.append(f"{n_assessments} assessment{'s' if n_assessments != 1 else ''}")
        flash(f"“{topic.title}” is used by {' and '.join(uses)}, so it cannot be deleted. "
              "Move or delete those first.", "error")
        return redirect(url_for("lecturer.topics"))
    db.session.delete(topic)
    db.session.commit()
    flash(f"Deleted week {topic.week}: {topic.title}")
    return redirect(url_for("lecturer.topics"))
