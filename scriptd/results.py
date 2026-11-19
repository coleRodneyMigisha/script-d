"""T23: results for the lecturer (US-09), override (US-10), CSV export (US-11) and release (US-12)."""
from flask import abort, g, redirect, render_template, request, url_for

from .extensions import db
from .models import Answer, Assessment, Submission, User, utcnow
from .scoping import in_unit
from .views import lecturer


def percentage(score: int, total: int) -> float:
    """One decimal, as the wireframes show. A total of 0 gives 0.0 instead of dividing by zero."""
    return round(100 * score / total, 1) if total else 0.0


@lecturer.get("/assessments/<int:assessment_id>/results")
def results(assessment_id):
    assessment = in_unit(Assessment, assessment_id)  # 404 for an assessment of another unit
    submissions = (db.session.query(Submission)
                   .join(User, Submission.student_id == User.id)
                   .filter(Submission.assessment_id == assessment.id)
                   .order_by(User.username).all())
    rows = [{"submission": s,
             "percent": percentage(s.total_marks, assessment.total_marks),
             "overridden": any(a.override_marks is not None for a in s.answers)}
            for s in submissions]
    return render_template("lecturer/results.html", assessment=assessment, rows=rows)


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
    if not (marks_text.isascii() and marks_text.isdigit()) or int(marks_text) > top:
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
    return redirect(url_for("lecturer.script", submission_id=submission.id))