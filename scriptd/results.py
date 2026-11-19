"""T23: results for the lecturer (US-09), override (US-10), CSV export (US-11) and release (US-12)."""
from flask import render_template

from .extensions import db
from .models import Assessment, Submission, User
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