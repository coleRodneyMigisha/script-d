"""Course units (CR-03): the lecturer chooses the unit they are setting for, and the student opens the units they take.

A lecturer may teach several units and a unit may have several lecturers; a student may take several units. Every
lecturer page except the home page works on the chosen unit (g.unit); the choice is kept in the session and checked
against the units the lecturer teaches on every request.
"""
from flask import abort, flash, g, redirect, render_template, request, session, url_for
from flask_login import current_user

from .extensions import db
from .models import Assessment, CourseUnit, Submission, User, utcnow
from .views import lecturer, student

SESSION_KEY = "unit_id"
NO_UNIT_NEEDED = {"lecturer.home", "lecturer.choose_unit"}


def taught_units() -> list[CourseUnit]:
    return (db.session.query(CourseUnit).filter(CourseUnit.lecturers.any(User.id == current_user.id))
            .order_by(CourseUnit.code).all())


def active_unit(units: list[CourseUnit]) -> CourseUnit | None:
    """The chosen unit, or the only one the lecturer teaches. None when they must still choose."""
    chosen = next((u for u in units if u.id == session.get(SESSION_KEY)), None)
    if chosen is None and len(units) == 1:
        chosen = units[0]
    if chosen is not None:
        session[SESSION_KEY] = chosen.id
    return chosen


@lecturer.before_request
def require_unit():
    units = taught_units()
    g.units, g.unit = units, active_unit(units)
    if g.unit is None and request.endpoint not in NO_UNIT_NEEDED:
        flash("Choose the course unit you are setting for.")
        return redirect(url_for("lecturer.home"))


@lecturer.get("/", endpoint="home")
def lecturer_home():
    return render_template("lecturer/home.html", units=g.units, unit=g.unit)


@lecturer.post("/unit")
def choose_unit():
    chosen = next((u for u in g.units if str(u.id) == request.form.get("unit_id", "")), None)
    if chosen is None:
        flash("Choose one of the course units you teach.", "error")
        return redirect(url_for("lecturer.home"))
    session[SESSION_KEY] = chosen.id
    flash(f"Setting for {chosen.code} {chosen.name}.")
    return redirect(url_for("lecturer.assessments"))


# ---------------------------------------------------------------- student side
def status_of(assessment: Assessment, submitted_ids: set[int], now) -> str:
    """US-06 AC1: submitted, open, not yet open or closed."""
    if assessment.id in submitted_ids:
        return "submitted"
    if now < assessment.opens_at:
        return "not yet open"
    return "open" if now <= assessment.deadline else "closed"


def my_unit(unit_id: int) -> CourseUnit:
    unit = db.session.get(CourseUnit, unit_id)
    if unit is None or current_user not in unit.students:
        abort(404)  # a unit the student does not take looks like no unit at all
    return unit


@student.get("/", endpoint="home")
def student_home():
    units = sorted(db.session.query(CourseUnit).filter(CourseUnit.students.any(User.id == current_user.id)).all(),
                   key=lambda u: u.code)
    counts = {u.id: db.session.query(Assessment).filter_by(course_unit_id=u.id, status="published").count()
              for u in units}
    return render_template("student/home.html", units=units, counts=counts)


@student.get("/units/<int:unit_id>")
def unit_page(unit_id):
    unit = my_unit(unit_id)
    now = utcnow()
    rows = (db.session.query(Assessment).filter_by(course_unit_id=unit.id, status="published")
            .order_by(Assessment.deadline, Assessment.id).all())
    submitted = {s.assessment_id for s in db.session.query(Submission).filter_by(student_id=current_user.id)}
    return render_template("student/unit.html", unit=unit,
                           rows=[(a, status_of(a, submitted, now)) for a in rows])
