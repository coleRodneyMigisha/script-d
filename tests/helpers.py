"""
    Helpers the review-request tests share.
"""
from scriptd.models import Answer, Assessment, Submission, User


QUIZ = "Week 3 quiz: SQL basics"


def submit_directly(db, username, title=QUIZ):
    """
        Give `username` a submission of an assessment without going through the form. Every answer is worth 1 mark.
    """
    a = db.session.query(Assessment).filter_by(title=title).one()
    student = db.session.query(User).filter_by(username=username).one()
    sub = Submission(assessment=a, student=student, answers=[Answer(question=q, response="x", auto_marks=1) for q in a.questions])

    sub.recompute_total()
    db.session.add(sub)
    db.session.commit()

    return a, sub