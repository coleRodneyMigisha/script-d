"""T23: results for the lecturer (US-09), override (US-10), CSV export (US-11) and release (US-12)."""
import csv
import io

from flask import Response, abort, flash, g, redirect, render_template, request, url_for
from flask_login import current_user

from .extensions import db
from .models import Answer, Assessment, Submission, User, utcnow
from .scoping import in_unit, parse_uint
from .views import lecturer, student
from decimal import ROUND_HALF_UP, Decimal


def half_up(value, places: int = 1) -> float:
    """Round half-up, as docs/design.md says (Python's round() sends exact halves to the even digit)."""
    return float(Decimal(str(value)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def percentage(score: int, total: int) -> float:
    """One decimal, rounded half-up, as the wireframes show. A total of 0 gives 0.0 instead of dividing by zero."""
    return half_up(100 * score / total, 1) if total else 0.0


def performance_summaries(assessment, submissions):
    """
    Calculate question-level and topic-level performance for an assessment.

    Final marks use an override when one exists, otherwise the automatic mark.
    Unmarked answers are excluded from averages.
    """

    # Collect all marked answers, grouped by question.
    marks_by_question = {}

    for submission in submissions:
        for answer in submission.answers:
            final_mark = answer.final_marks

            # An answer without a final mark cannot contribute to an average.
            if final_mark is None:
                continue

            marks_by_question.setdefault(answer.question_id, []).append(
                final_mark
            )

    # Build one result row for every question in the assessment.
    question_rows = []

    for question in assessment.questions:
        marks = marks_by_question.get(question.id, [])

        if marks:
            average_marks = sum(marks) / len(marks)
            average_percent = round(
                100 * average_marks / question.marks, 1
            )
        else:
            average_marks = None
            average_percent = None

        question_rows.append({
            "question": question,
            "response_count": len(marks),
            "average_marks": (
                round(average_marks, 2)
                if average_marks is not None else None
            ),
            "average_percent": average_percent,
        })

    # Group question percentages by topic.
    percentages_by_topic = {}

    for row in question_rows:
        topic_id = row["question"].topic_id

        if row["average_percent"] is not None:
            percentages_by_topic.setdefault(topic_id, []).append(
                row["average_percent"]
            )

    # Build one result row for every topic included in the assessment.
    topic_rows = []

    for topic in assessment.topics:
        percentages = percentages_by_topic.get(topic.id, [])

        average_percent = (
            round(sum(percentages) / len(percentages), 1)
            if percentages else None
        )

        topic_rows.append({
            "topic": topic,
            "question_count": len(
                [q for q in assessment.questions if q.topic_id == topic.id]
            ),
            "average_percent": average_percent,
        })

    return question_rows, topic_rows


@lecturer.get("/results", endpoint="results_index")
def results_index():
    """CR-UI-07: the sidebar Results page, listing published assessments for the chosen unit."""
    rows = (db.session.query(Assessment).filter_by(course_unit_id=g.unit.id, status="published")
            .order_by(Assessment.deadline.desc(), Assessment.id.desc()).all())
    return render_template("lecturer/results_index.html", rows=rows)


@lecturer.get("/assessments/<int:assessment_id>/results")
def results(assessment_id):
    assessment = in_unit(Assessment, assessment_id)

    submissions = (
        db.session.query(Submission)
        .join(User, Submission.student_id == User.id)
        .filter(Submission.assessment_id == assessment.id)
        .order_by(User.username)
        .all()
    )

    rows = [
        {
            "submission": submission,
            "percent": percentage(
                submission.total_marks,
                assessment.total_marks
            ),
            "overridden": any(
                answer.override_marks is not None
                for answer in submission.answers
            ),
        }
        for submission in submissions
    ]

    question_rows, topic_rows = performance_summaries(
        assessment,
        submissions
    )

    return render_template(
        "lecturer/results.html",
        assessment=assessment,
        rows=rows,
        question_rows=question_rows,
        topic_rows=topic_rows,
    )


def option_text(question, value):
    """MCQ answers and guide entries hold an option id; show the option's wording instead."""
    option = next((o for o in question.options if str(o.id) == str(value)), None)
    return option.text if option else value


def script_rows(submission):
    assessment = submission.assessment
    guide = assessment.guide
    position = {q.id: i for i, q in enumerate(assessment.questions)}
    rows = []
    for answer in sorted(submission.answers, key=lambda a: position.get(a.question_id, 0)):
        question = answer.question
        entry = guide.entry_for(question.id) if guide else None
        correct = entry.correct_answer if entry else question.guide_answer()
        response = answer.response
        if question.type == "mcq":
            response, correct = option_text(question, response), option_text(question, correct)
        rows.append({"answer": answer, "question": question, "response": response, "correct": correct})
    return rows


def script_page(submission, errors=None, form=None, status=200):
    assessment = submission.assessment
    return render_template("lecturer/script.html", submission=submission, rows=script_rows(submission),
                           percent=percentage(submission.total_marks, assessment.total_marks),
                           errors=errors or {}, form=form or {}), status


@lecturer.get("/submissions/<int:submission_id>")
def script(submission_id):
    submission = db.session.get(Submission, submission_id)
    if submission is None or submission.assessment.course_unit_id != g.unit.id:
        abort(404)  # also 404 for a script of another lecturer's unit
    return script_page(submission)


@lecturer.post("/answers/<int:answer_id>/override")
def override_answer(answer_id):
    answer = db.session.get(Answer, answer_id)
    if answer is None or answer.submission.assessment.course_unit_id != g.unit.id:
        abort(404)
    submission = answer.submission
    top = answer.question.marks
    marks_text = request.form.get("marks", "").strip()
    reason = request.form.get("reason", "").strip()

    error = None
    if parse_uint(marks_text) is None or parse_uint(marks_text) > top:
        error = f"Marks must be a whole number from 0 to {top}."  # also rejects "-1", "abc" and blank
    elif not reason:
        error = "Give a reason for the override."
    elif len(reason) > 255:
        error = "Keep the reason to 255 characters."
    if error:
        return script_page(submission, errors={answer.id: error},
                           form={answer.id: {"marks": marks_text, "reason": reason}}, status=400)

    answer.override_marks = int(marks_text)
    answer.override_reason = reason
    answer.overridden_at = utcnow()
    submission.recompute_total()  # DM-9: the only place a total changes
    db.session.commit()
    flash(f"Saved: {submission.student.username}, mark {answer.override_marks} of {top} "
          f"(automatic mark {answer.auto_marks} is kept). Total is now {submission.total_marks}.")
    return redirect(url_for("lecturer.script", submission_id=submission.id))


@lecturer.post("/assessments/<int:assessment_id>/release")
def release(assessment_id):
    """US-12: release results for the whole assessment. One way, so no un-release route."""
    assessment = in_unit(Assessment, assessment_id)
    assessment.results_released = True
    db.session.commit()
    flash("Results released. Students can now see their marks and the correct answers.")
    return redirect(url_for("lecturer.results", assessment_id=assessment.id))


def safe_cell(value):
    """Stop spreadsheet formula injection: a leading = + - @ gets an apostrophe in front."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


@lecturer.get("/assessments/<int:assessment_id>/results.csv")
def results_csv(assessment_id):
    assessment = in_unit(Assessment, assessment_id)
    submissions = (db.session.query(Submission)
                   .join(User, Submission.student_id == User.id)
                   .filter(Submission.assessment_id == assessment.id)
                   .order_by(User.username).all())
    buffer = io.StringIO()
    writer = csv.writer(buffer, quoting=csv.QUOTE_ALL)
    writer.writerow(['username', "score", "total", "percentage", "submitted_at"])
    for s in submissions:
        writer.writerow([safe_cell(s.student.username),
                         s.total_marks,  # final marks: recompute_total() already uses overrides (R-5)
                         assessment.total_marks,
                         f"{percentage(s.total_marks, assessment.total_marks):.1f}",
                         s.submitted_at.isoformat(timespec="minutes")])
    return Response(buffer.getvalue(), content_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="results-{assessment.id}.csv"'})


@student.get("/submissions/<int:submission_id>/result")
def my_result(submission_id):
    submission = db.session.get(Submission, submission_id)
    if submission is None or submission.student_id != current_user.id:
        abort(404)  # another student's result looks the same as a missing one
    assessment = submission.assessment
    if not assessment.results_released:
        # Rows are not even built before release, so no correct answer can reach the template.
        return render_template("student/result.html", submission=submission, released=False)
    return render_template("student/result.html", submission=submission, released=True,
                           rows=script_rows(submission),
                           percent=percentage(submission.total_marks, assessment.total_marks))