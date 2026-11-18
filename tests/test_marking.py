"""T22: deterministic pure marking rules."""

from types import SimpleNamespace
from decimal import Decimal

import pytest

from scriptd.marking import mark_answer
from markupsafe import escape


def entry(answer, marks=2, tolerance=None):
    return SimpleNamespace(
        correct_answer=answer,
        marks=marks,
        tolerance=tolerance,
    )


@pytest.mark.parametrize(
    "response, expected",
    [
        ("12", 2),
        ("7", 0),
        ("", 0),
        (None, 0),
    ],
)
def test_mcq_marks_only_the_exact_option_id(response, expected):
    assert mark_answer(
        "mcq",
        response,
        entry("12", marks=2),
    ) == expected


@pytest.mark.parametrize(
    "response, expected",
    [
        ("true", 1),
        ("false", 0),
        ("TRUE", 1),
        ("True", 1),
        ("", 0),
        (None, 0),
    ],
)
def test_true_false_is_case_insensitive(response, expected):
    assert mark_answer(
        "true_false",
        response,
        entry("true", marks=1),
    ) == expected


@pytest.mark.parametrize(
    "response, expected",
    [
        ("Paris", 2),
        (" paris ", 2),
        ("PARIS", 2),
        ("Paris   city", 0),
        ("Paris.", 0),
        ("", 0),
        (None, 0),
    ],
)
def test_exact_text_normalizes_spaces_and_case_but_not_punctuation(
    response, expected
):
    assert mark_answer(
        "exact_text",
        response,
        entry("Paris", marks=2),
    ) == expected


@pytest.mark.parametrize(
    "response, expected",
    [
        ("9.81", 2),
        ("9.80", 2),
        ("9.82", 2),
        ("9.79", 0),
        ("abc", 0),
        ("1,000", 0),
        ("-3", 2),
        ("", 0),
        (None, 0),
    ],
)
def test_numeric_uses_decimal_tolerance(response, expected):
    assert str(escape(
        mark_answer(
            "numeric",
            response,
            entry("9.81", marks=2, tolerance=Decimal("0.01")),
        ) == expected
    ))


def test_unknown_question_type_scores_zero():
    assert mark_answer(
        "essay",
        "anything",
        entry("anything", marks=5),
    ) == 0


def test_marking_is_deterministic():
    guide_entry = entry(
        "9.81",
        marks=2,
        tolerance=Decimal("0.01"),
    )

    first = mark_answer("numeric", "9.82", guide_entry)
    second = mark_answer("numeric", "9.82", guide_entry)

    assert first == second == 2
