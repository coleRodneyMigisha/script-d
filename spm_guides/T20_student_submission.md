# T20: student flow, view, answer and submit before the deadline

**WBS:** 2.4 Builder and submission. **Milestone:** M2. **Estimate:** 3 h. **Depends on:** T15, T18 (both done).
**Stories:** US-06 (take and submit), US-02 (ownership and role checks).

## Goal

A student sees the published assessments in their course units, opens one, answers it, and submits. The server accepts one submission per student per assessment, records the time on the server, and rejects anything after the deadline.

## What already exists

- `scriptd/models.py`: `Submission` (one per student and assessment, unique constraint, `submitted_at` in UTC, `total_marks`) and `Answer` (one per question, `response`, `auto_marks`, `override_marks`). Use these as they are. Do not add columns unless a test forces it.
- `scriptd/units.py`: `unit_page` already lists published assessments for a unit. Check what the student sees there.
- `scriptd/views.py`: the `student` blueprint is guarded by `role_required("student")`. Add routes to it, not to a new blueprint.
- `scriptd/assessments.py`: the builder. Look at how `opens_at` and `deadline` are parsed and stored (EAT input, UTC storage). Reuse the same conversion when you show deadlines.
- `scriptd/questions.py`: question types are `mcq`, `true_false`, `exact_text`, `numeric`.

## Build steps

1. **Write the tests first** (in `tests/test_submission.py`, a new file):
   - a student sees only published assessments in their enrolled units (not drafts, not other units);
   - the assessment page shows each question in the form that matches its type (radio buttons for MCQ, true/false choice, text box, number box);
   - submitting stores one `Submission` with a server timestamp and one `Answer` per question;
   - a second submit for the same assessment is refused and the first answers are unchanged;
   - a submit after `deadline` is refused by the server, even when the form was opened before the deadline;
   - a student opening another student's submission by changing the id gets 403 or 404 (US-02 AC2);
   - a student opening a lecturer URL gets 403 (US-02 AC1).
   Run them and watch them fail.
2. **Student list:** the student home or unit page lists each published assessment with its deadline and status: not started, submitted, or closed (US-06 AC1).
3. **Assessment page:** a GET that shows the questions. Build the form from the question type. Hide the form when the assessment is closed or already submitted, but do not rely on that alone.
4. **Submit route:** a POST that checks, in this order: the user is the student, the assessment is published, the time is before the deadline, no submission exists yet. Then it writes the `Submission` and its `Answer` rows in one transaction. Use `datetime.now(timezone.utc)` on the server.
5. **Confirmation page:** show the time of submission and say that answers are now read-only (US-06 AC3, AC4).
6. **Validation:** a numeric answer must parse, a text answer is trimmed and capped at 1000 characters (the `Answer.response` column size), and an MCQ answer must be one of the question's options. Reject with a clear message, never a crash (US-14).
7. **Run all tests.** Then look at the pages in a browser by running `flask --app scriptd run` (or the command in `__main__.py`).

## Checks before you tick T20

- [ ] All tests in `tests/test_submission.py` pass, and the full suite still passes.
- [ ] Deadline test: submit one second after the deadline is refused, and the database has no new row.
- [ ] Ownership test: a student cannot read another student's answers by changing the URL.
- [ ] You have tried a submission by hand in a browser as a student from `seed.py`.
- [ ] Commit with a message such as `T20: student submission with deadline and one-submission rule (US-06)`.
- [ ] Evidence: save the test output and a screenshot in `evidence/2026-11-18/`.

## Watch out for

- The deadline comparison must use aware UTC datetimes. The database stores naive UTC in some places (check `models.py` `utcnow`). Mixing them causes errors or wrong results.
- Two browser tabs submitting at once: the unique constraint on `(assessment_id, student_id)` is the real guard. Catch the integrity error and show the "already submitted" message.
- Do not show the marking guide or correct answers on this page (US-02 AC3). They are not needed for T20, but do not add them by accident.
