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
    )
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _secret_key(instance)

    db.init_app(app)
    from . import models  # noqa: F401  (register the tables with the metadata)
    from .views import bp
    app.register_blueprint(bp)
    _register_commands(app)
    return app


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
