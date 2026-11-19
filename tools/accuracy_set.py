"""
T25 test set: 10 objective items, response banks with hand-marked expectations,
and 30 synthetic submissions (sub01..sub30, no real names).

Expected marks come from docs/design.md section 2 (rules R-1, R-2, rule N, numeric parsing)
and section 3 (MT-01 to MT-16). They do not come from the engine.
"""
import csv
from pathlib import Path

# item number: (type, marks, guide answer, tolerance, question text, options or None)
ITEMS = {
    1: ("mcq", 1, "2", None, "Which clause filters rows?",
        ["SELECT", "WHERE", "ORDER BY", "GROUP BY"]),
    2: ("mcq", 1, "3", None, "Which join keeps every row of the left table?",
        ["INNER JOIN", "RIGHT JOIN", "LEFT JOIN", "CROSS JOIN"]),
    3: ("mcq", 2, "1", None, "Which normal form removes repeating groups?",
        ["First", "Second", "Third", "BCNF"]),
    4: ("true_false", 1, "true", None, "ORDER BY sorts ascending unless told otherwise.", None),
    5: ("true_false", 1, "false", None, "A weak entity has a primary key of its own.", None),
    6: ("exact_text", 1, "Kampala", None, "What is the capital city of Uganda?", None),
    7: ("exact_text", 2, "Lake Victoria", None, "What is the largest lake in Africa?", None),
    8: ("exact_text", 2, "DROP TABLE", None, "Name the command that removes a table.", None),
    9: ("numeric", 2, "9.81", "0.01", "Standard gravity in m/s^2, to two decimal places.", None),
    10: ("numeric", 2, "42", "0", "What is 6 times 7?", None),
}

# For MCQ the response is the option POSITION (1 to 4); the script maps it to the option id.
# (response, is_correct)
BANK = {
    1: [("2", 1), ("2", 1), ("2", 1), ("1", 0), ("3", 0), ("4", 0), ("", 0)],
    2: [("3", 1), ("3", 1), ("1", 0), ("2", 0), ("4", 0), ("", 0)],
    3: [("1", 1), ("1", 1), ("2", 0), ("3", 0), ("4", 0), ("", 0)],
    4: [("true", 1), ("true", 1), ("true", 1), ("false", 0), ("", 0)],
    5: [("false", 1), ("false", 1), ("true", 0), ("true", 0), ("", 0)],
    6: [("Kampala", 1), ("kampala", 1), ("KAMPALA", 1), ("  kampala ", 1), ("Kampala.", 0),
        ("Kampla", 0), ("Kampala city", 0), ("Kam pala", 0), ("Entebbe", 0), ("", 0), ("   ", 0)],
    7: [("Lake Victoria", 1), ("lake   victoria", 1), ("LAKE VICTORIA", 1), (" Lake  Victoria ", 1),
        ("Victoria", 0), ("Lake Victoria Nyanza", 0), ("LakeVictoria", 0), ("lake victoria.", 0),
        ("Lake Albert", 0), ("", 0)],
    8: [("DROP TABLE", 1), ("drop table", 1), ("Drop  Table", 1), ("DROP", 0), ("DROP TABLES", 0),
        ("drop table;", 0), ("DELETE TABLE", 0), ("TRUNCATE TABLE", 0), ("", 0)],
    9: [("9.81", 1), ("9.82", 1), ("9.80", 1), ("9.8", 1), ("+9.81", 1), ("9.810", 1), ("09.81", 1),
        ("9.83", 0), ("9.79", 0), ("9.821", 0), ("9.7", 0), ("-9.81", 0), ("10", 0), ("9.", 0), ("", 0)],
    10: [("42", 1), ("42.0", 1), ("42.00", 1), ("+42", 1), ("042", 1), ("42.", 1), (" 42 ", 1),
         ("42.01", 0), ("41.99", 0), ("-42", 0), ("43", 0), ("0.42", 0), ("", 0)],
}

# Numeric responses in a bad format. The submit route rejects them with 400, so they cannot be
# stored through the app. They are checked by calling the marking function directly. All score 0.
# (item, response)
DIRECT_INVALID = [
    (10, "abc"), (10, "1,000"), (10, "1/2"), (10, "4.2e1"), (10, "forty two"),
    (10, "4 2"), (10, "--42"), (10, "42%"), (9, "9,81"), (9, "nine point eight"),
]

N_SUBMISSIONS = 30


def submissions():
    """Deterministic: submission i takes bank entry (i + 3*item) mod len(bank) for each item."""
    rows = []
    for i in range(N_SUBMISSIONS):
        for item in ITEMS:
            bank = BANK[item]
            response, correct = bank[(i + 3 * item) % len(bank)]
            marks = ITEMS[item][1] if correct else 0
            rows.append((f"sub{i + 1:02d}", item, response, marks))
    return rows


if __name__ == "__main__":
    rows = submissions()
    with open("submissions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["submission", "item", "response"])
        w.writerows((s, i, r) for s, i, r, _ in rows)
    with open("hand_marks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["submission", "item", "expected mark"])
        w.writerows((s, i, m) for s, i, _, m in rows)
    print(len(rows), "answers")
