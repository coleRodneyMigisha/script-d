"""Pages. T14 provides only the skeleton page; login (T15) and the lecturer and student screens follow."""
from flask import Blueprint, render_template

from .extensions import db
from .models import Assessment, Question, Topic, User

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    counts = {
        "students": db.session.query(User).filter_by(role="student").count(),
        "topics": db.session.query(Topic).count(),
        "questions": db.session.query(Question).count(),
        "assessments": db.session.query(Assessment).count(),
    }
    return render_template("index.html", counts=counts)
