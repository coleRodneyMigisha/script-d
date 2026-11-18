# T21: marking guide entry, one per assessment, validated

**WBS:** 2.5 Marking guide and auto-marking. **Milestone:** none (feeds M3). **Estimate:** 2 h. **Depends on:** T18 (done).
**Stories:** US-07 (one marking guide per assessment). **Rules:** `docs/design.md` sections on the guide (DM-4, DM-5, integrity rule 2).

## Goal

For each assessment, the lecturer has one marking guide. It holds the correct answer, tolerance and marks for each question, copied when the assessment is published. The lecturer can review and correct it. An incomplete guide blocks publishing.

## What already exists

- `scriptd/models.py`: `MarkingGuide` (one per assessment, `version` starts at 1, `updated_at`) and `GuideEntry` (one per question, `correct_answer`, `tolerance`, `marks`, unique per guide and question).
- `build_guide(assessment)` in `scriptd/models.py` already copies each question's answer into a new guide. Read it before you write anything. Decide whether T21 uses it as is or calls it from the publish route.
- `Question.guide_answer()`: for MCQ it returns the correct option's id, and it returns `None` if there is not exactly one correct option. This is the hook for the "incomplete guide" check.
- `scriptd/assessments.py`: the publish step sets `status = "published"` (around line 153). That is where the check goes.

## Build steps

1. **Tests first** (new file `tests/test_marking_guide.py`):
   - publishing an assessment builds one guide with one entry per question, each with the right answer, tolerance and marks;
   - an MCQ with no correct option, or with two, blocks publishing with a message that names the question;
   - a numeric question with no answer blocks publishing;
   - the lecturer can correct an entry's answer, and the guide `version` goes up by one;
   - a student cannot see the guide (US-02 AC3): the route returns 403, and the student's pages show no answers.
   Run them and watch them fail.
2. **Guide page** (lecturer only, under `/lecturer/`): list each question with its correct answer, tolerance and marks. Show the entries as they will be used, not the raw database values.
3. **Correction route:** edit one entry, validate it (marks at least 1, tolerance only for numeric, answer matches the type), save, and bump `version`. Do not re-mark submissions here: that is T36 later. Only record that the guide changed.
4. **Publish check:** before `status` becomes `published`, make sure every question has a complete entry. Show the errors in the builder and keep the assessment in draft.
5. **Lock after publish:** the guide can still be corrected after publishing (US-07 AC3), but the question list cannot change (existing check in `assessments.py`).

## Checks before you tick T21

- [ ] `tests/test_marking_guide.py` passes, and the full suite still passes.
- [ ] Publish an assessment with one broken MCQ in the seed data by hand. It must be refused with a message.
- [ ] Log in as a student and try the guide URL. It must be refused.
- [ ] Commit, for example `T21: marking guide built on publish, validated, versioned (US-07)`.
- [ ] Evidence: test output and the guide page in `evidence/2026-11-18/`.

## Watch out for

- A guide copied at publish time is a snapshot. If you let the questions change later, the guide and the bank drift apart. The existing lock prevents that. Keep it.
- `correct_answer` for MCQ is an option id stored as text. Compare as strings, and check the option belongs to the question.
- Keep the marking rules out of the templates. The engine in T22 reads the guide, not the form.
