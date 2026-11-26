"""script'd v1.0: set it, write it, marked in seconds.

Application factory. Run the app with `python -m scriptd` (creates and seeds the database on first start), or use
the Flask commands:

    flask --app scriptd init-db [--reset]
    flask --app scriptd seed [--reset]
    flask --app scriptd run
"""
import secrets
from pathlib import Path

import click
from flask import Flask

from .extensions import db


def _secret_key(instance: Path) -> str:
    """A random key kept in instance/secret_key, so sessions survive restarts without a key in the repo."""
    path = instance / "secret_key"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
        path.chmod(0o600)
    return path.read_text().strip()


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    instance = Path(app.instance_path)
    instance.mkdir(parents=True, exist_ok=True)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{instance / 'scriptd.sqlite'}",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=1024 * 1024,  # no form here is near 1 MiB; a bigger body is refused with 413
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _secret_key(instance)

    from .scoping import BoundedIntConverter
    app.url_map.converters["int"] = BoundedIntConverter
    db.init_app(app)
    from . import auth, models  # noqa: F401  (models: register the tables with the metadata)
    from . import assessments, questions, results, units  # noqa: F401  (add their routes to the lecturer and student blueprints)
    from .views import TABS, lecturer, main, student
    auth.init_app(app)
    assessments.init_app(app)
    app.jinja_env.filters["rich"] = questions.rich
    for blueprint in (main, lecturer, student):
        app.register_blueprint(blueprint)
    _register_errors(app)

    @app.context_processor
    def tabs():
        from flask import g, url_for
        from flask_login import current_user
        have = app.view_functions  # a menu entry shows only once its page exists, so the guides can be applied one by one
        menu = [t for t in TABS.get(getattr(current_user, "role", None), []) if t[0] in have]
        return {"tabs": menu, "unit": g.get("unit"), "units": g.get("units", []), "has": have,
                "units_url": url_for("lecturer.units" if "lecturer.units" in have else "lecturer.home")}

    _register_commands(app)
    return app


def _register_errors(app: Flask) -> None:
    from flask import render_template

    messages = {
        400: ("That request could not be read", None),
        403: ("This page is not yours to open", "It belongs to another role."),
        404: ("No such page", "The address may be mistyped."),
        405: ("That action is not allowed here", "This address does not accept that kind of request. Use the links and buttons on the page."),
        413: ("That request was too large", "Send less data and try again."),
        500: ("Something went wrong on our side", "The problem has been noted. Go back and try again in a moment."),
    }

    def handler(error):
        code = getattr(error, "code", None) or 500
        title, default = messages[code]
        detail = error.description if code == 400 else default
        return render_template("error.html", title=title, detail=detail, code=code), code

    for code in messages:
        app.register_error_handler(code, handler)


def _register_commands(app: Flask) -> None:
    from .seed import has_data, seed

    @app.cli.command("init-db")
    @click.option("--reset", is_flag=True, help="Drop every table first (deletes all data).")
    def init_db(reset):
        """Create the database tables."""
        if reset:
            db.drop_all()
        db.create_all()
        click.echo("Tables ready.")

    @app.cli.command("seed")
    @click.option("--reset", is_flag=True, help="Drop and recreate every table before seeding.")
    def seed_cmd(reset):
        """Load the synthetic seed data (NFR-02)."""
        if reset:
            db.drop_all()
        db.create_all()
        if has_data():
            raise click.ClickException("The database already has data. Use --reset to replace it.")
        counts = seed()
        click.echo("Seeded: " + ", ".join(f"{v} {k}" for k, v in counts.items()))
