"""Sign-in, sign-out and access control (T15: US-01 log in, US-02 role-based access).

Three guards run on every request, so a page added later is protected without remembering a decorator:
  1. CSRF: every POST must carry the session's token (forms include it via csrf_field()).
  2. Sign-in: everything except the login page and static files needs a signed-in user (US-02 AC4).
  3. Role: the lecturer and student blueprints refuse the other role with HTTP 403 (US-02 AC1).
Pages for signed-in users are sent with Cache-Control: no-store, so after sign-out the back button cannot show
them from the browser cache (US-01 AC4).
"""
import secrets
from urllib.parse import urlsplit

from flask import (Blueprint, Flask, abort, flash, redirect, render_template, request, session, url_for)
from flask_login import LoginManager, current_user, login_user, logout_user
from markupsafe import Markup

from .extensions import db
from .models import User

bp = Blueprint("auth", __name__)
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.session_protection = "strong"

PUBLIC_ENDPOINTS = {"auth.login", "static"}
LOGIN_ERROR = "Invalid username or password."  # one message for any failure (US-01 AC2)
HOME = {"lecturer": "lecturer.home", "student": "student.home"}


@login_manager.user_loader
def load_user(user_id: str) -> User | None:
    return db.session.get(User, int(user_id))


def home_url(user: User) -> str:
    return url_for(HOME[user.role])


def csrf_token() -> str:
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_urlsafe(32)
    return session["_csrf"]


def csrf_field() -> Markup:
    return Markup(f'<input type="hidden" name="_csrf" value="{csrf_token()}">')


def safe_next(target: str | None) -> str | None:
    """Only follow a `next` that stays on this site (no open redirect)."""
    if not target:
        return None
    parts = urlsplit(target)
    if parts.scheme or parts.netloc or not target.startswith("/") or target.startswith("//"):
        return None
    return target


def role_required(role: str):
    """before_request hook for a blueprint that belongs to one role."""
    def check():
        if current_user.role != role:
            abort(403)
    return check


def init_app(app: Flask) -> None:
    login_manager.init_app(app)
    app.register_blueprint(bp)
    app.jinja_env.globals["csrf_field"] = csrf_field

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            expected = session.get("_csrf")
            sent = request.form.get("_csrf", "")
            if not expected or not secrets.compare_digest(sent, expected):
                abort(400, description="The form expired. Go back, reload the page and try again.")

    @app.before_request
    def require_sign_in():
        if request.endpoint is None or request.endpoint in PUBLIC_ENDPOINTS:
            return None
        if not current_user.is_authenticated:
            target = request.full_path.rstrip("?") if request.method == "GET" else None
            return redirect(url_for("auth.login", next=target if target != "/" else None))
        return None

    @app.after_request
    def no_store_when_signed_in(response):
        if current_user.is_authenticated and request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(home_url(current_user))
    username = ""
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.session.query(User).filter_by(username=username).one_or_none()
        if user is not None and user.check_password(password):
            next_url = safe_next(request.args.get("next"))
            session.clear()  # drop anything from before sign-in (session fixation)
            login_user(user)
            return redirect(next_url or home_url(user))
        error = LOGIN_ERROR
    status = 401 if error else 200
    return render_template("login.html", username=username, error=error), status


@bp.post("/logout")
def logout():
    logout_user()
    session.clear()
    flash("You have signed out.")
    return redirect(url_for("auth.login"))
