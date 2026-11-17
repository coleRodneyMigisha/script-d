"""Rows of the unit the lecturer is working on (CR-03).

One place decides that a row of another unit does not exist for this lecturer, so no page can forget the check.
Interface: `in_unit(Model, id)` returns the row or ends the request with 404. Call it only on lecturer pages, where
`g.unit` is set by units.require_unit.
"""
from flask import abort, g

from .extensions import db


def in_unit(model, row_id: int):
    row = db.session.get(model, row_id)
    if row is None or row.course_unit_id != g.unit.id:
        abort(404)
    return row
