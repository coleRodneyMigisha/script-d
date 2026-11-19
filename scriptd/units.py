"""Course units (CR-03): the lecturer chooses the unit they are setting for, and the student opens the units they take.

A lecturer may teach several units and a unit may have several lecturers; a student may take several units. Every
lecturer page except the home page works on the chosen unit (g.unit); the choice is kept in the session and checked
against the units the lecturer teaches on every request.
"""
from flask import abort, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError
from flask_login import current_user

from .extensions import db
from .models import Answer, Assessment, CourseUnit, Submission, User, utcnow
from .questions import parse_decimal
from .views import lecturer, student
from .marking import mark_answer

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
    """US-06 AC1: submitted, not started, not yet open or closed."""
    if assessment.id in submitted_ids:
        return "submitted"
    if now < assessment.opens_at:
        return "not yet open"
    return "not started" if now <= assessment.deadline else "closed"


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
    mine = {s.assessment_id: s.id for s in db.session.query(Submission).filter_by(student_id=current_user.id)}
    submitted = set(mine)  # status_of still takes a set of assessment ids
    return render_template("student/unit.html", unit=unit, mine=mine,
                           rows=[(a, status_of(a, submitted, now)) for a in rows])
    return render_template("student/unit.html", unit=unit,
                           rows=[(a, status_of(a, submitted, now)) for a in rows])


@student.get("/assessments/<int:assessment_id>")
def assessment_page(assessment_id):
    assessment = db.session.get(Assessment, assessment_id)

    if assessment is None or assessment.status != "published":
        abort(404)

    #A student must be enrolled in the assessment's course unit.
    my_unit(assessment.course_unit_id)

    now = utcnow()
    already_submitted = any(
        submission.student_id == current_user.id
        for submission in assessment.submissions
    )

    return render_template(
        "student/assessment.html",
        assessment=assessment,
        already_submitted=already_submitted,
        is_open=assessment.is_open(now)
    )


@student.post("/assessments/<int:assessment_id>/submit")
def submit_assessment(assessment_id):
    assessment = db.session.get(Assessment, assessment_id)

    if assessment is None or assessment.status != "published":
        abort(404)

    # This also returns 404 if the student is not enrolled in this unit.
    my_unit(assessment.course_unit_id)

    now = utcnow()
    if not assessment.is_open(now):
        abort(400, description="This assessment is closed and cannot be submitted.")

    existing = db.session.query(Submission).filter_by(
        assessment_id=assessment.id,
        student_id=current_user.id,
    ).one_or_none()

    if existing is not None:
        abort(400, description="You have already submitted this assessment.")

    expected_fields = {f"q_{question.id}" for question in assessment.questions}
    submitted_fields = {
        key for key in request.form
        if key.startswith("q_")
    }

    unexpected = submitted_fields - expected_fields
    if unexpected:
        abort(400, description="The submission contains an unknown question.")

    answers = []

    for question in assessment.questions:
        field = f"q_{question.id}"
        response = request.form.get(field, "").strip()

        if len(response) > 1000:
            abort(
                400,
                description=f"Answer {question.id} is too long. "
                            "Answers must be at most 1000 characters.",
            )

        if question.type == "mcq" and response:
            valid_option_ids = {str(option.id) for option in question.options}
            if response not in valid_option_ids:
                abort(400, description=f"Answer {question.id} is not a valid option.")

        elif question.type == "true_false" and response:
            if response not in {"true", "false"}:
                abort(400, description=f"Answer {question.id} must be true or false.")

        elif question.type == "numeric" and response:
            if parse_decimal(response) is None:
                abort(400, description=f"Answer {question.id} must be a plain number.")

        guide = assessment.guide
        if guide is None:
            abort(400, description="This assessment has no marking guide.")

        entry = guide.entry_for(question.id)
        if entry is None:
            abort(400, description="This assessment has an incomplete marking guide.")

        answers.append(
            Answer(
                question_id=question.id,
                response=response,
                auto_marks=mark_answer(question.type, response, entry),
                guide_version=guide.version,
            )
        )

    submission = Submission(
        assessment_id=assessment.id,
        student_id=current_user.id,
        submitted_at=now,
        answers=answers,
    )
    submission.recompute_total()
    db.session.add(submission)

    try:
        db.session.flush()
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        abort(400, description="You have already submitted this assessment.")

    return redirect(
        url_for("student.submission_confirmation", submission_id=submission.id)
    )


@student.get("/submissions/<int:submission_id>")
def submission_confirmation(submission_id):
    submission = db.session.get(Submission, submission_id)

    if submission is None or submission.student_id != current_user.id:
        abort(404)

    return render_template(
        "student/submission_confirmation.html",
        submission=submission
    )