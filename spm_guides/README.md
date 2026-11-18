# SPM project: guides for finishing the work

**Project:** script'd, in `/home/kingcole/Documents/uniAssignments/year_3_sem_1/spm-proj`
**Plan:** `PLAN.md` (baseline v1.0). Requirements: `docs/requirements.md`. Data model and marking rules: `docs/design.md`.
**Current state (18 Nov 2026):** 125 tests pass (`.venv/bin/python -m pytest -q`). T14 to T18 are done: login, course units, topics, question bank, and the assessment builder. The models for submissions, answers and marking guides already exist in `scriptd/models.py`.

## What to do, in order

| Day | Task | Guide | Done when (from PLAN.md and requirements) |
|---|---|---|---|
| Wed 18 Nov | T20, student flow | `T20_student_submission.md` | US-06 acceptance 1 to 5 pass, and the US-02 ownership checks pass |
| Wed 18 Nov | T21, marking guide | `T21_marking_guide.md` | US-07 acceptance 1 to 2 pass |
| Wed 18 Nov | T22, auto-marking engine | `T22_auto_marking_engine.md` | US-08 acceptance 1 to 3 pass, with unit tests |
| Sat 21 Nov | T19, report sections (a) to (d) | `T19_report_sections.md` | Drafts of sections 2 to 5 exist in the report |

T20 depends on T15 and T18, both done. T21 depends on T18. T22 depends on T21. So the order above is forced.

## Ground rules from PLAN.md section 0.1

- **The work is yours.** The guides say what to build and how to check it. They do not write the code. The report must disclose AI use, as rule 4 says.
- **Log what happens.** Record the day's hours and tasks in `docs/status-log.md` each evening. Never edit a past row.
- **Keep the decision log current.** Any choice that differs from `docs/design.md` goes in `docs/decision-log.md`.
- **Test data is synthetic.** No real student names or numbers in the repo or the evidence.
- **Definition of done (PLAN.md 8.1):** tests green, code committed, no access-control leak, inputs validated, docs updated, task ticked, hours logged, evidence saved.

## Commands you will use

```bash
cd /home/kingcole/Documents/uniAssignments/year_3_sem_1/spm-proj
.venv/bin/python -m pytest -q            # all tests
.venv/bin/python -m pytest -q tests/test_assessments.py   # one file
```
