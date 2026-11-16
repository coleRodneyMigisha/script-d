"""Pages. Each role has its own blueprint; auth.role_required guards the whole blueprint (US-02).

Lecturer pages live under /lecturer/ and student pages under /student/. T16 onwards add their pages to these
blueprints and to the TABS lists, which drive the index tabs on the sheet.
"""
from flask import Blueprint, redirect, render_template
from flask_login import current_user

from .auth import home_url, role_required

main = Blueprint("main", __name__)
lecturer = Blueprint("lecturer", __name__, url_prefix="/lecturer")
student = Blueprint("student", __name__, url_prefix="/student")
lecturer.before_request(role_required("lecturer"))
student.before_request(role_required("student"))

TABS = {
    "lecturer": [("lecturer.home", "Home")],
    "student": [("student.home", "Home")],
}


@main.get("/")
def index():
    return redirect(home_url(current_user))


@lecturer.get("/")
def home():
    return render_template("lecturer/home.html")


@student.get("/", endpoint="home")
def student_home():
    return render_template("student/home.html")
