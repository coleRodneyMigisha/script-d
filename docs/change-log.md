# Change log: script'd

Process: PLAN.md section 10. Each change is logged **the same day it is raised**, with the real date and the person who raised it. The
student builds nothing for a change until the lecturer has decided. Approved changes produce a new baseline (v1.1, v1.2 …) of the
schedule and budget spreadsheets; the student records draws on the reserve in `script-d_Budget.xlsx → Reserve log`.

## Change requests (after charter approval on 13 Nov; baseline v1.0 frozen 14 Nov)

| CR ID | Date raised | Raised by (role) | Description | Scope impact | Schedule impact | Cost impact (h / UGX) | Risk & quality impact | Options | Decision | Decided by / date | Evidence | New baseline | Implemented | Verified | Closed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CR-01 | 2026-11-14 | Student (PM) | Working calendar changes to Mon–Sat (no work on Sundays, the student's Sabbath). Project period becomes 14 working days, Thu 12 Nov – **Fri 27 Nov** (approved charter: 12–25 Nov), still before the submission deadline of Wed 2 Dec | None | End date +2 days (25 → 27 Nov); milestones after 14 Nov move to the next working day; Sundays 15 and 22 Nov not worked | 0 h / UGX 0 (same 97.5 h BAC over the same number of working days) | R13 (lecturer may read the exam's '14 calendar days' strictly); daily load stays ~7.5 h, which lowers R02 pressure; quality unchanged | (a) approve: 27 Nov; (b) reject: finish by 25 Nov, Sundays off, ~8.7 h/day, T24/T33 cut first if SPI < 0.9 (PLAN.md section 4.3) | *Pending* | Lecturer; requested by email 14 Nov 19:16 | D-14; baseline email `evidence/2026-11-14/2026-11-14_baseline_email-to-lecturer-redacted.pdf` | v1.0 is built on (a); v1.1 if (b) | | | |
| CR-02 | 2026-11-16 | Student (PM) | Add an activity-on-node network diagram of the baseline (ES, EF, LS, LF, total and free float for every task; critical path) as a schedule-analysis figure for the report. `docs/network/build.py` generates it from PLAN.md section 4. **The student built it on 16 Nov before logging it, so step 3 (decide before building) was skipped** (R09 triggered) | Adds one project-management artefact (report figure); product scope none | None: about 0.5 h on 16 Nov, outside the schedule rows; no task moves | 0.5 h (not in BAC; no reserve draw) / UGX 0 | Quality gain: the CPM check confirms the critical path in PLAN 4.1 and finds 12 tasks whose CP flag in PLAN 4 differs from the computed float (T10 is critical; T09, T12, T15, T20, T26, T30, T31, T39, T41, T47 and T51 have float). Risk R09 | (a) accept: use it in the report and correct the CP column in v1.1 if one is issued; (b) reject: leave it out of the report | *Pending* | Lecturer; to be raised in progress update #1 (19 Nov) | commit 7019616; `docs/network/` | - | Built 16 Nov (before the decision) | | |
| | CR-03 | 2026-11-17 | Student (PM) | Course units. A lecturer chooses the course unit they are setting for; a lecturer may teach several units and a unit may have several lecturers. Topics, questions and assessments belong to a unit. A student sees the units they are enrolled in, opens one, and sees its tests and assignments with the lecturer's name under each. Reverses assumption A-04 and design decision DM-2 (one course). **The student built it on 17 Nov before the lecturer decided, so step 3 (decide before building) was skipped** (R09 triggered again) | Adds a course-unit entity, lecturer-unit and student-unit links, a unit selector, a student unit page; touches US-03, US-04, US-05 and US-06 (student dashboard). Changes A-04 and DM-2 | None: built on 17 Nov outside the schedule rows (T17 and T18 were finished first); no task moves | Estimate 3 h (not in BAC; the 6 h reserve is already committed to the recovery plan, so no reserve draw); actual hours recorded at day close / UGX 0 | Risk R09 (change built before the decision); quality: tests rewritten for unit scoping. Seed data gains a second unit and a second lecturer | (a) accept: keep it and issue baseline v1.1; (b) reject: remove it and return to one course (revert to commit `2a669b1`, the last commit before CR-03) | *Pending* | Lecturer; to be raised in progress update #1 (19 Nov) | commits for CR-03 after `2a669b1` | - | Built 17 Nov (before the decision) | | |
| | | | | | | | | | | | | | | |

## Scope requests before the baseline (initial scope, not change requests)

Anything the lecturer asks for at the approval meeting (12 Nov) or before the baseline is frozen (13 Nov) is part of
the initial scope. The student records each such request here and updates the charter; it does not go through change control.

| Date | Raised by | Request | Outcome (added / declined / deferred) | Where reflected |
|---|---|---|---|---|
| | | | | |

## Hypothetical change analysis

The student writes this analysis only if no real change request has been raised by Sat 21 Nov (task T37). It goes in
a separate section headed **"HYPOTHETICAL CHANGE: this did not happen"**, with no dates, approvals or signatures presented as real.
