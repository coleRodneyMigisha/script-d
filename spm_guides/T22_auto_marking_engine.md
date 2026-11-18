# T22: auto-marking engine for objective types, with unit tests

**WBS:** 2.5 Marking guide and auto-marking. **Milestone:** M3 (with T23). **Estimate:** 3 h. **Depends on:** T21.
**Stories:** US-08 (automatic marking). **Target:** 100% agreement with hand marking, measured in T25.

## Goal

When a submission arrives, every objective answer is marked against the guide. The same input always gives the same mark. Each question scores full marks or zero.

## The rules (from requirements US-08 and design.md)

| Type | Rule |
|---|---|
| MCQ | The response is the chosen option id. Exact match with the guide's option id. |
| True/false | Exact match on `true` or `false`. |
| Exact text | Trim the ends, collapse inner runs of spaces to one, ignore case. Then compare. |
| Numeric | Parse the response as a plain number. Full marks if the absolute difference from the correct answer is at most the tolerance. |

Decisions the student already confirmed (design.md): punctuation counts in exact text, numbers are plain (no commas, no units), and the deadline is inclusive.

## Build steps

1. **Pure functions first, no database.** Create `scriptd/marking.py` with one function for each type, plus `mark_answer(question_type, response, entry) -> int`. Keep it free of Flask so it can be unit tested.
2. **Tests first** (`tests/test_marking.py`). Write a table of cases per type:
   - MCQ: the right option full marks; a different option zero; no answer zero; an option id from another question zero.
   - True/false: `True`, `TRUE` and `true` all mean true, if the design allows case-insensitive words (check design.md before you decide).
   - Exact text: extra spaces and case are ignored; punctuation is not ignored (`Paris.` vs `Paris` is a mismatch); empty answer is zero.
   - Numeric: exactly on the value full marks; on the edge of tolerance full marks; just outside zero; `abc` zero; `1,000` zero (plain numbers only); negative numbers work.
   - Determinism: marking the same input twice gives the same result.
   Run them and watch them fail.
3. **Wire it up.** On submit (T20), for each `Answer` call the engine with the guide entry for that question. Store `auto_marks` and `guide_version`. Then call `recompute_total()` on the `Submission`.
4. **Re-mark hook.** Write a function `remark_assessment(assessment)` that re-marks every submission using the current guide. T36 will test it. You only need the function and one test here.
5. **Unparseable input:** never raise. Treat any response that cannot be parsed as zero and never crash the submit (US-14).

## Checks before you tick T22

- [ ] `tests/test_marking.py` passes, and the full suite passes.
- [ ] A submission made by hand in the browser is marked the moment it is sent (US-08 AC1).
- [ ] Run the same submission twice through the engine and compare: identical.
- [ ] Commit in logical steps: the pure engine, then the wiring, then the re-mark function.
- [ ] Evidence: test output in `evidence/2026-11-18/` and a note in `docs/decision-log.md` for each rule you had to interpret.

## Watch out for

- Floating point: use `Decimal` for numeric comparison, not `float`. The model already uses `ExactDecimal` for tolerance.
- Exact text: `" ".join(response.split())` handles all whitespace, but check you also strip case with `casefold()` consistently.
- Do not let the engine read the question body or the form. It should take only the response and the guide entry, so the tests stay small.
- The marks column is an integer. A question with marks 0 is not allowed (the model says at least 1), so the engine does not need to handle it.
