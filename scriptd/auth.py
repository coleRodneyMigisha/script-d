"""Sign-in, sign-out and access control (T15: US-01 log in, US-02 role-based access).

Three guards run on every request, so a page added later is protected without remembering a decorator:
  1. CSRF: every POST must carry the session's token (forms include it via csrf_field()).
  2. Sign-in: everything except the login page and static files needs a signed-in user (US-02 AC4).
  3. Role: the lecturer and student blueprints refuse the other role with HTTP 403 (US-02 AC1).
Pages for signed-in users are sent with Cache-Control: no-store, so after sign-out the back button cannot show
them from the browser cache (US-01 AC4).
"""
import secrets
import re
from urllib.parse import urlsplit

from flask import (Blueprint, Flask, abort, flash, redirect, render_template, request, session, url_for)
from flask_login import LoginManager, current_user, login_user, logout_user
from markupsafe import Markup
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import RegistrationNumber, User

bp = Blueprint("auth", __name__)
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.session_protection = "strong"

PUBLIC_ENDPOINTS = {"auth.login", "auth.signup", "static"}
LOGIN_ERROR = "Invalid username or password."  # one message for any failure (US-01 AC2)
# CR-05: the format of a registration number decides the role. The pre-loaded list must agree.
NUMBER_FORMATS = {
    "student": re.compile(r"[SJM]\d{2}[A-Z]\d{2}/\d{3}"),  # S24B23/006: intake, year, programme, number
    "lecturer": re.compile(r"STAFF/\d{3}"),                  # STAFF/014
}
FORMAT_ERROR = "Enter a registration number like S24B23/006 or STAFF/014."
NUMBER_ERROR = "That registration number cannot be used to sign up."  # one message: not listed, claimed, or wrong role
PASSWORD_MIN = 8
PASSWORD_MAX = 128  # hashing a megabyte password would be a cheap way to slow the server down
NAME_MAX = 100
HOME = {"lecturer": "main.unit_landing", "student": "main.unit_landing"}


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
    def security_headers(response):
        """Low-risk browser hardening on every response: no MIME sniffing, no framing (clickjacking), no referrer."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Content-Security-Policy", "frame-ancestors 'none'")
        response.headers.setdefault("Referrer-Policy", "same-origin")
        return response

    @app.after_request
    def no_store_when_signed_in(response):
        if current_user.is_authenticated and request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        flash(f"You are already signed in as {current_user.display_name} ({current_user.username}). "
              "If you are someone else, sign out first.")
        return redirect(home_url(current_user))
    username = ""
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.session.query(User).filter_by(username=username).one_or_none()
        if user is not None and len(password) <= PASSWORD_MAX and user.check_password(password):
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


def role_for_number(number: str) -> str | None:
    """The role a normalised registration number's format gives, or None if it fits no format."""
    return next((role for role, pattern in NUMBER_FORMATS.items() if pattern.fullmatch(number)), None)


def normalise_number(raw: str) -> str:
    return raw.strip().upper()


@bp.route("/signup", methods=["GET", "POST"])
def signup():
    """CR-05: create an account for a number on the pre-loaded list. Checks run in this order: format, display name,
    password, then the list (so the list is only asked about well-formed requests)."""
    if current_user.is_authenticated:
        return redirect(home_url(current_user))
    values = {"reg_no": "", "display_name": ""}
    errors: dict[str, str] = {}
    if request.method == "POST":
        number = normalise_number(request.form.get("reg_no", ""))
        name = " ".join(request.form.get("display_name", "").split())
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        values = {"reg_no": number, "display_name": name}
        role = role_for_number(number)
        if role is None:
            errors["reg_no"] = FORMAT_ERROR
        if not name:
            errors["display_name"] = "Enter the name to show on your pages."
        elif len(name) > NAME_MAX:
            errors["display_name"] = f"The name can be at most {NAME_MAX} characters."
        if len(password) < PASSWORD_MIN:
            errors["password"] = f"The password must be at least {PASSWORD_MIN} characters."
        elif len(password) > PASSWORD_MAX:
            errors["password"] = f"The password can be at most {PASSWORD_MAX} characters."
        elif password != confirm:
            errors["confirm"] = "The two passwords do not match."
        if not errors:
            user = claim_number(number, role, name, password)
            if user is None:
                errors["reg_no"] = NUMBER_ERROR
            else:
                session.clear()
                login_user(user)
                return redirect(home_url(user))
    status = 400 if errors else 200
    return render_template("signup.html", values=values, errors=errors), status


def claim_number(number: str, role: str, name: str, password: str) -> User | None:
    """Claim a listed, unclaimed number whose listed role matches its format. None if any of that fails."""
    entry = db.session.query(RegistrationNumber).filter_by(number=number).one_or_none()
    if entry is None or entry.claimed_by_id is not None or entry.role != role:
        return None
    user = User(username=number, display_name=name, role=role)
    user.set_password(password)
    try:
        db.session.add(user)
        db.session.flush()
        if role == "student":  # lecturers start with no units (they add or join, CR-04)
            for unit in entry.units:
                unit.students.append(user)
        # Claim only if still unclaimed: two sign-ups racing for one number cannot both win.
        won = db.session.query(RegistrationNumber).filter_by(id=entry.id, claimed_by_id=None).update(
            {"claimed_by_id": user.id})
        if won != 1:
            db.session.rollback()
            return None
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None
    return user
