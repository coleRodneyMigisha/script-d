"""Rows of the unit the lecturer is working on (CR-03).

One place decides that a row of another unit does not exist for this lecturer, so no page can forget the check.
Interface: `in_unit(Model, id)` returns the row or ends the request with 404. Call it only on lecturer pages, where
`g.unit` is set by units.require_unit.
"""
from flask import abort, g
from werkzeug.routing import IntegerConverter, ValidationError

from .extensions import db


ID_MAX = 2**31 - 1  # the largest id a row can have; anything bigger cannot exist (and would overflow SQLite)


def parse_uint(text: str, maximum: int = ID_MAX) -> int | None:
    """A whole number typed as plain ASCII digits, 0..maximum; None for anything else.

    str.isdigit() alone also accepts characters such as "²" and "٣", which int() then rejects with a crash, and a
    string of thousands of digits makes int() raise too. Every form and query-string number goes through here.
    """
    text = text.strip()
    if not (text.isascii() and text.isdigit()) or len(text) > 10:
        return None
    number = int(text)
    return number if number <= maximum else None


class BoundedIntConverter(IntegerConverter):
    """<int:id> in a URL: an id above ID_MAX is 'no such page' instead of an error from the database."""

    regex = r"[0-9]+"  # the default \d+ also matches Arabic-Indic and other digits

    def to_python(self, value):
        number = int(value)
        if number > ID_MAX:
            raise ValidationError()
        return number


def in_unit(model, row_id: int):
    row = db.session.get(model, row_id)
    if row is None or row.course_unit_id != g.unit.id:
        abort(404)
    return row
