"""
    Pure, deterministic marking rules for objective question types
"""

from decimal import Decimal, InvalidOperation


def _plain_decimal(value: str | None) -> Decimal | None:
    """
        Parse the project's plain-number format, or return None
    """
    if value is None:
        return None

    text = str(value).strip()
    body = text[1:] if text[:1] in "+-" else text

    if not body:
        return None

    if body.count(".") > 1:
        return None

    if not body.replace(".", "").isdigit():
        return None

    if not body.isascii():
        return None

    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _full_or_zero(is_correct: bool, marks: int) -> int:
    return marks if is_correct else 0


def mark_mcq(response, entry) -> int:
    """
        MCQ responses are exact option IDs.
    """

    if response is None:
        return 0

    return _full_or_zero(
        str(response) == str(entry.correct_answer),
        entry.marks
    )


def mark_true_false(response, entry) -> int:
    """
    True or False responses compare case-sensitivity.
    """

    if response is None:
        return 0

    submitted = str(response).strip().casefold()
    correct = str(entry.correct_answer).strip().casefold()

    if submitted not in {"true", "false"}:
        return 0

    return _full_or_zero(submitted == correct, entry.marks)


def mark_exact_text(response, entry) -> int:
    """
        Text compare after whitespace normalization and case folding.
    """

    if response is None:
        return 0

    submitted = " ".join(str(response).split()).casefold()
    correct = " ".join(str(entry.correct_answer).split()).casefold()

    if not submitted:
        return 0

    return _full_or_zero(submitted == correct, entry.marks)


def mark_numeric(response, entry) -> int:
    """
        Numeric responses use exact Decimal arithmetic and tolerance.
    """
    submitted = _plain_decimal(response)
    correct = _plain_decimal(entry.correct_answer)
    tolerance = _plain_decimal(entry.tolerance)

    if submitted is None or correct is None or tolerance is None:
        return 0

    if tolerance < 0:
        return 0

    return _full_or_zero(abs(submitted - correct) <= tolerance, entry.marks)


def mark_answer(question_type: str, response, entry) -> int:
    """
        Return full marks or zero for one response and guide entry.
    """

    if question_type == "mcq":
        return mark_mcq(response, entry)
    if question_type == "true_false":
        return mark_true_false(response, entry)
    if question_type == "exact_text":
        return mark_exact_text(response, entry)
    if question_type == "numeric":
        return mark_numeric(response, entry)

    return 0