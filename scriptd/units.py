"""Course units (CR-03): the lecturer chooses the unit they are setting for, and the student opens the units they take.

A lecturer may teach several units and a unit may have several lecturers; a student may take several units. Every
lecturer page except the home page works on the chosen unit (g.unit); the choice is kept in the session and checked
against the units the lecturer teaches on every request.
"""
import sqlalchemy as sa
from flask import abort, flash, g, redirect, render_template, request, session, url_for
from sqlalchemy.exc import IntegrityError
from flask_login import current_user

from .extensions import db
from .models import Answer, Assessment, CourseUnit, Submission, User, utcnow
from .questions import parse_decimal
from .results import percentage
from .scoping import parse_uint
from .views import lecturer, main, student
from .marking import mark_answer

SESSION_KEY = "unit_id"
NO_UNIT_NEEDED = {
    "lecturer.home",
    "lecturer.units",
    "lecturer.choose_unit",
    "lecturer.add_unit",
    "lecturer.join_unit",
}
CODE_MAX, NAME_MAX = 20, 100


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


def joinable_units() -> list[CourseUnit]:
    """Units the signed-in lecturer does not teach yet (CR-04)."""
    taught = {u.id for u in g.units}
    return [u for u in db.session.query(CourseUnit).order_by(CourseUnit.code) if u.id not in taught]


def render_units(status=200, **forms):
    return render_template("lecturer/units.html", units=g.units, unit=g.unit,
                           joinable=joinable_units(), **forms), status


@main.get("/units", endpoint="unit_landing")
def unit_landing():
    """First page after sign-in: open an existing unit or browse units to join."""
    if current_user.role == "lecturer":
        landing_units = taught_units()
    else:
        landing_units = enrolled_units()
    current_ids = {unit.id for unit in landing_units}
    browse_units = [unit for unit in db.session.query(CourseUnit).order_by(CourseUnit.code)
                    if unit.id not in current_ids]
    return render_template("unit_landing.html", landing_units=landing_units, browse_units=browse_units,
                           hide_sidebar=True)


@lecturer.get("/", endpoint="home")
def lecturer_home():
    published = []
    pending_release = []
    if g.unit is not None:
        published = (db.session.query(Assessment).filter_by(course_unit_id=g.unit.id, status="published")
                     .order_by(Assessment.deadline, Assessment.id).all())
        pending_release = [a for a in published if a.submissions and not a.results_released]
    return render_template(
        "lecturer/home.html",
        units=g.units,
        unit=g.unit,
        published_count=len(published),
        student_count=len(g.unit.students) if g.unit else 0,
        pending_release_count=len(pending_release),
        pending_release=pending_release,
    )

@lecturer.get("/units", endpoint="units")
def units_page():
    return render_units()

@lecturer.post("/units/add")
def add_unit():
    """CR-04 (1): add a course unit; the creator teaches it. Checked here, not only in the browser."""
    code = request.form.get("code", "").strip()
    name = " ".join(request.form.get("name", "").split())
    errors = {}
    if not code:
        errors["code"] = "Enter the course unit code."
    elif len(code) > CODE_MAX:
        errors["code"] = f"The code can be at most {CODE_MAX} characters."
    elif db.session.query(CourseUnit.id).filter(sa.func.lower(CourseUnit.code) == code.lower()).first():
        errors["code"] = "A course unit with that code already exists."
    if not name:
        errors["name"] = "Enter the course unit name."
    elif len(name) > NAME_MAX:
        errors["name"] = f"The name can be at most {NAME_MAX} characters."
    if errors:
        return render_units(400, add_values={"code": code, "name": name}, add_errors=errors)
    unit = CourseUnit(code=code, name=name, lecturers=[current_user])
    db.session.add(unit)
    try:
        db.session.commit()
    except IntegrityError:  # two lecturers adding the same code at once
        db.session.rollback()
        return render_units(400, add_values={"code": code, "name": name},
                           add_errors={"code": "A course unit with that code already exists."})
    flash(f"Added {unit.code} {unit.name}. You teach it now.")
    return redirect(url_for("lecturer.home"))


@lecturer.post("/units/join")
def join_unit():
    """CR-04 (2): add the signed-in lecturer to an existing unit. No approval from its other lecturers (known
    limitation, change log CR-04)."""
    unit_id = parse_uint(request.form.get("unit_id", ""))
    unit = db.session.get(CourseUnit, unit_id) if unit_id is not None else None
    if unit is None:
        return render_units(400, join_value=request.form.get("unit_id", ""),
                            join_error="Choose a course unit from the list.")
    if unit.id in {u.id for u in g.units}:
        return render_units(400, join_value=str(unit.id), join_error=f"You already teach {unit.code}.")
    unit.lecturers.append(current_user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return render_units(400, join_error=f"You already teach {unit.code}.")
    flash(f"You now teach {unit.code} {unit.name}.")
    return redirect(url_for("main.unit_landing"))


@lecturer.post("/unit")
def choose_unit():
    chosen = next((u for u in g.units if str(u.id) == request.form.get("unit_id", "")), None)
    if chosen is None:
        flash("Choose one of the course units you teach.", "error")
        return redirect(url_for("lecturer.home"))
    session[SESSION_KEY] = chosen.id
    flash(f"Setting for {chosen.code} {chosen.name}.")
    return redirect(url_for("lecturer.home"))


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


def enrolled_units() -> list[CourseUnit]:
    return sorted(db.session.query(CourseUnit).filter(CourseUnit.students.any(User.id == current_user.id)).all(),
                  key=lambda u: u.code)


@student.post("/units/enroll")
def enroll_unit():
    """Immediately enrol the signed-in student in a browsed course unit."""
    unit_id = parse_uint(request.form.get("unit_id", ""))
    unit = db.session.get(CourseUnit, unit_id) if unit_id is not None else None
    if unit is None:
        flash("Choose a course unit from the available list.", "error")
        return redirect(url_for("main.unit_landing"))
    if unit in enrolled_units():
        flash(f"You are already enrolled in {unit.code}.", "error")
        return redirect(url_for("main.unit_landing"))
    unit.students.append(current_user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash(f"You are already enrolled in {unit.code}.", "error")
        return redirect(url_for("main.unit_landing"))
    flash(f"You are now enrolled in {unit.code} · {unit.name}.")
    return redirect(url_for("main.unit_landing"))


@student.get("/gradebook")
def gradebook():
    """CR-UI-08: one student's own marks. Only their submissions are read, only for units they take, and marks appear
    only after the lecturer has released results."""
    units = enrolled_units()
    unit_ids = [u.id for u in units]
    chosen = parse_uint(request.args.get("unit", ""))
    shown_ids = [chosen] if chosen in unit_ids else unit_ids
    assessments = (db.session.query(Assessment).filter(Assessment.course_unit_id.in_(shown_ids),
                                                       Assessment.status == "published")
                   .order_by(Assessment.course_unit_id, Assessment.deadline, Assessment.id).all()) if shown_ids else []
    mine = {s.assessment_id: s for s in db.session.query(Submission).filter_by(student_id=current_user.id)}
    now, rows = utcnow(), []
    for a in assessments:
        sub = mine.get(a.id)
        released = sub is not None and a.results_released
        rows.append({
            "assessment": a, "submission": sub, "released": released, "status": status_of(a, set(mine), now),
            "score": sub.total_marks if released else None, "total": a.total_marks if released else None,
            "percent": percentage(sub.total_marks, a.total_marks) if released else None,
        })
    return render_template("student/gradebook.html", rows=rows, units=units, chosen=chosen if chosen in unit_ids else None)


CALENDAR_LABELS = {"not yet open": "Upcoming", "not started": "Open", "closed": "Closed", "submitted": "Submitted"}


@student.get("/calendar")
def calendar():
    """CR-UI-09: monthly calendar of published assessments in the student's own units."""
    from calendar import monthrange
    from datetime import date, datetime, timedelta
    from zoneinfo import ZoneInfo

    eat = ZoneInfo("Africa/Kampala")
    now = utcnow()
    today = now.replace(tzinfo=ZoneInfo("UTC")).astimezone(eat).date()

    month_value = request.args.get("month", "")
    try:
        year, month = (int(part) for part in month_value.split("-", 1))
        if not 1 <= month <= 12 or not 1 <= year <= 9998:
            raise ValueError
        first = date(year, month, 1)
    except (TypeError, ValueError):
        first = today.replace(day=1)

    selected_value = request.args.get("date", "")
    try:
        selected = date.fromisoformat(selected_value)
        if selected.year != first.year or selected.month != first.month:
            raise ValueError
    except (TypeError, ValueError):
        selected = today if (today.year, today.month) == (first.year, first.month) else first

    unit_ids = [u.id for u in enrolled_units()]
    assessments = (db.session.query(Assessment).filter(Assessment.course_unit_id.in_(unit_ids),
                                                       Assessment.status == "published")
                   .order_by(Assessment.opens_at, Assessment.id).all()) if unit_ids else []
    submitted = {s.assessment_id for s in db.session.query(Submission).filter_by(student_id=current_user.id)}

    # Convert stored UTC timestamps to East Africa Time before assigning calendar dates.
    events = []
    by_day = {}
    for assessment in assessments:
        opens = assessment.opens_at.replace(tzinfo=ZoneInfo("UTC")).astimezone(eat)
        closes = assessment.deadline.replace(tzinfo=ZoneInfo("UTC")).astimezone(eat)
        event = {
            "assessment": assessment,
            "state": CALENDAR_LABELS[status_of(assessment, submitted, now)],
            "opens": opens,
            "closes": closes,
        }
        events.append(event)
        day = opens.date()
        while day <= closes.date():
            by_day.setdefault(day, []).append(event)
            day += timedelta(days=1)

    # Build complete Monday-first weeks, including adjacent-month dates for a continuous grid.
    offset = first.weekday()
    days_in_month = monthrange(first.year, first.month)[1]
    cell_count = ((offset + days_in_month + 6) // 7) * 7
    grid_start = first - timedelta(days=offset)
    weeks = []
    for start in range(0, cell_count, 7):
        weeks.append([grid_start + timedelta(days=start + i) for i in range(7)])

    selected_events = by_day.get(selected, [])
    previous_month = (first - timedelta(days=1)).replace(day=1)
    next_month = (first.replace(day=28) + timedelta(days=4)).replace(day=1)
    return render_template(
        "student/calendar.html", weeks=weeks, by_day=by_day, selected=selected, today=today,
        first=first, previous_month=previous_month, next_month=next_month,
        selected_events=selected_events, event_count=len(events),
    )


@student.get("/units/<int:unit_id>")
def unit_page(unit_id):
    unit = my_unit(unit_id)
    now = utcnow()
    rows = (db.session.query(Assessment).filter_by(course_unit_id=unit.id, status="published")
            .order_by(Assessment.deadline, Assessment.id).all())
    mine = {s.assessment_id: s.id for s in db.session.query(Submission).filter_by(student_id=current_user.id)}
    submitted = set(mine)  # status_of still takes a set of assessment ids
    assessment_rows = [(a, status_of(a, submitted, now)) for a in rows]
    awaiting_release_count = sum(1 for a, _ in assessment_rows
                                 if a.id in mine and not a.results_released)
    released_count = sum(1 for a, _ in assessment_rows
                         if a.id in mine and a.results_released)
    upcoming_count = sum(1 for a, state in assessment_rows if state == "not yet open")
    open_count = sum(1 for a, state in assessment_rows if state == "not started")
    return render_template(
        "student/unit.html",
        unit=unit,
        mine=mine,
        rows=assessment_rows,
        published_count=len(rows),
        upcoming_count=upcoming_count,
        open_count=open_count,
        awaiting_release_count=awaiting_release_count,
        released_count=released_count,
    )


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
            if response.casefold() not in {"true", "false"}:  # any case, as the marking engine reads it (D-17)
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