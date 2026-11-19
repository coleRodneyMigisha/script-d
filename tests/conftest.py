from datetime import date

import pytest

from scriptd import create_app
from scriptd.extensions import db as _db
from scriptd.seed import seed

SEED_DAY = date(2026, 11, 16)  # fixed so date tests do not depend on when they run


@pytest.fixture
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.sqlite'}",
    })
    with app.app_context():
        _db.create_all()
        yield app
        _db.session.remove()


@pytest.fixture
def db(app):
    return _db


@pytest.fixture
def seeded(db):
    # Relative to today (seed () defaults to today in EAT), so the open assessments stay open whenever the suit runs.
    return seed()


@pytest.fixture
def client(app):
    return app.test_client()
