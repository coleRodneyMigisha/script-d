"""One command to start (NFR-01): `python -m scriptd`.

Creates the tables, seeds the synthetic data if the database is empty, then serves on http://127.0.0.1:5000.
"""
from . import create_app
from .extensions import db
from .seed import LECTURER, LECTURER_2, STUDENT_PASSWORD, has_data, seed


def main() -> None:
    app = create_app()
    with app.app_context():
        db.create_all()
        if not has_data():
            seed()
            print(f"Seeded demo data. Lecturers: {LECTURER[0]}, {LECTURER_2[0]} / {LECTURER[2]}; "
                  f"students: student01-student20 / {STUDENT_PASSWORD}")
    app.run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
