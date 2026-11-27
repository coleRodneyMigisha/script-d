# Section (e): Execution and control

## 1. How the work was run

Each working day began with a **risk review**: I checked whether any risk had become more likely, read it against the previous day's SPI, and decided whether to act. Each day ended with a **status-log row** and dated **evidence**. The review was skipped on 17 Nov, and rows 1 and 2 were filled late, on 14 Nov.

The day's tasks came from the baseline v1.0 schedule, and a task counted as done only when its "done when" line was met. No project work was done on 13 Nov because of other commitments (I-02). The **recovery plan** (D-13) kept the baseline, used the 6 h reserve (T34 and T35), dropped T28 and moved the lost work into 14, 16 and 17 Nov. The target for being back on the baseline dates is Mon 23 Nov. I do not work on Sundays (CR-01, D-14).

Changes follow the process in PLAN.md section 10, with one exception: I built CR-02 and CR-03 before the lecturer decided, which triggered risk R09 (see part 4).

## 2. Progress against baseline

This section reports progress from 12 to 18 November 2026, using the status log and the Schedule workbook’s Progress sheet, as cited in progress update #1. At the end of 13 November, planned value (PV) was 15.5 h and earned value (EV) was 4.75 h, giving an SPI of 0.31. This was the lowest point in the reporting period and followed the lost working day recorded under I-02. Recovery began on 14 November. By that day’s close, EV had risen to 16.0 h against PV of 23.5 h, giving an SPI of 0.68. By 18 November close, PV was 47.5 h, EV was 37.5 h and SPI was 0.79. Actual cost (AC) was 18.67 h and the cost performance index (CPI) was 2.01. Cash expenditure remained UGX 0.

| Date | PV (h) | EV (h) | AC (h) | SPI | CPI |
|---|---:|---:|---:|---:|---:|
| 13 Nov | 15.5 | 4.75 | 3.00 | 0.31 | 1.58 |
| 14 Nov | 23.5 | 16.0 | 8.00 | 0.68 | 2.00 |
| 18 Nov | 47.5 | 37.5 | 18.67 | 0.79 | 2.01 |

The delay affected several milestones. M0, planned for 12 November, was achieved on 13 November following I-01. M1, planned for 13 November, was achieved on 14 November at 19:16 following I-02. M2 moved from 17 to 18 November, and M3 moved from 18 to 19 November as the lost day carried forward through the recovery sequence. M4, the first progress update, was sent on 19 November at 14:40, on its baseline date. M5 is forecast to move one day, to 21 November; M6, M7 and M8 remain on their baseline dates.

At the 18 November status date, SPI was still below the 0.80 threshold and I-02 remained open. The recovery target is to return to baseline dates by Monday 23 November. The project end date remains Friday 27 November. The project is therefore recovering, but the schedule variance has not yet been eliminated.

## 3. Issues

Two issues are recorded in the issue log for this period. I-01 was raised on 12 November and classified as High, stakeholder/schedule, related to R05 and T03–T04. The lecturer was off campus, so the planned in-person approval meeting could not take place. The charter was emailed on 13 November at 02:10. At 04:22, the lecturer replied on WhatsApp that he had seen the documents and that the student could proceed without changes. I-01 was closed on 13 November, with the closure recorded on 14 November. The approval channel was WhatsApp rather than email or signature; this was documented in decision D-12.

I-02 was raised on 14 November and classified as Critical, schedule, related to R02 and R06. Its cause was that no project work was completed on 13 November because of other commitments, leaving T06–T13 unstarted. The corrected status-log figure for SPI at the end of that day is 0.31; the issue-log entry’s earlier estimate of approximately 0.37 was corrected in the following status-log row. The response was recovery plan D-13: retain and freeze baseline v1.0, use the six-hour reserve in T34–T35, drop optional task T28, and report the slip in the baseline email. I-02 remains open and is due to close when the project returns to baseline dates, targeted for Monday 23 November. SPI had recovered to 0.79 by 18 November but remained below 0.80.

The supplied T23 test reports show two test failures at step 5, followed by a passing suite at step 6; neither failure has a separate issue ID in the issue log. No further issues were formally logged in the issue log during the period.

## 4. Changes

Five change requests, CR-01 to CR-05, were raised after the charter was approved on 13 November. All five are in `docs/change-log.md`, and the lecturer’s replies and my readings of them are in the decision log (D-14, D-16, D-19). The table gives each request, its impact and its decision. The impact columns are copied from the change log.

| CR | Raised | Request | Impact (schedule, cost, risk) | Decision | Implemented and verified |
|---|---|---|---|---|---|
| CR-01 | 14 Nov | Mon–Sat working calendar, so the end date moves from 25 to 27 Nov and Sundays stay non-working | End date +2 days; cost 0 h; risk R13 (the lecturer may read “14 calendar days” strictly) | Approved by my reading of the lecturer’s email of 16 Nov 08:10 (D-16). v1.0 stands | In force from 14 Nov |
| CR-02 | 16 Nov | Activity-on-node network diagram with float and critical path | None on schedule; 0.5 h, outside the baseline; corrects the critical-path column; risk R09 | Approved (option a), by my reading of the reply of 20 Nov 08:32 (D-19) | Built 16 Nov, before the decision; verified 21 Nov against `docs/network/cpm-table.md` |
| CR-03 | 17 Nov | Course units (a lecturer teaches several units; students see the units they are enrolled in) | None on schedule; estimate 3 h; risk R09; tests rewritten for unit scoping | Approved (option a), as above | Built 17 Nov, before the decision; verified 21 Nov by the T32 regression (457 tests) |
| CR-04 | 17 Nov | Lecturers add and join course units | Estimate 1.5 h; joining needs no approval from the unit’s other lecturers (a known limitation) | Approved (option a), as above | Built 21 Nov (commit `97695a6`); 17 tests; full suite 260 |
| CR-05 | 17 Nov | Sign in or sign up by registration number, which decides the role | Estimate 3 h; risk R07 (access control) | Approved (option c: a pre-loaded list of registration numbers), as above | Built 21 Nov (commit `737cbd9`); 20 tests; full suite 260 |

**Process failures.** CR-02 and CR-03 were built before the lecturer decided, so step 3 of the change process (decide before building) was skipped and risk R09 was triggered on both occasions. CR-04 and CR-05 were logged first and built only after the decision. The change log records both facts as they happened.

**How the decisions were read.** The lecturer’s replies did not name each change. His email of 16 November (“Please go ahead. This has been approved.”) was read as approving the baseline and CR-01. His reply of 20 November to progress update #1 (“This is very good.”) was read as approving CR-02 to CR-05 with the options I recommended. Both readings are mine and are recorded as such (D-16, D-19). Progress update #1 asked the lecturer to confirm CR-01 by name.

**New baseline.** The approved changes added four tasks (T53 to T56, 8 h in total). The effort baseline moved from 97.5 h to 105.5 h, and baseline v1.1 was issued on 21 November (D-19). The v1.1 plan also corrected the critical-path column from the computed float. Milestone M5 was recorded the same day. The hours were added to the baseline because the 6 h change reserve was already committed to the recovery plan (I-04, D-13).

**Hypothetical change.** Because four real changes occurred and were approved, the hypothetical change analysis (T37) was not needed. It was released on 23 November (D-20), so no invented scenario sits beside the real log.

## 5. Evidence references

- **I-01 and charter approval:** `evidence/2026-11-13/2026-11-13_approval_charter-email-to-lecturer-redacted.pdf`; `evidence/2026-11-13/2026-11-13_approval_lecturer-go-ahead-file-note.md`; `docs/issue-log.md`; `docs/decision-log.md` (D-08 and D-12).
- **Baseline and recovery plan:** `evidence/2026-11-14/2026-11-14_baseline_email-to-lecturer-redacted.pdf`; `evidence/2026-11-14/2026-11-14_baseline_v1.0-plan.pdf`; `docs/issue-log.md`; `docs/decision-log.md` (D-13 and D-14); `PLAN.md`, sections 4.3 and 5.
- **Progress and earned value:** `docs/status-log.md`, rows 2–6; `deliverables/script-d_Schedule.xlsx`, Progress sheet; `evidence/2026-11-19/2026-11-19_progress-update-1.md`; `evidence/2026-11-19/2026-11-19_email_progress-update-1_redacted.pdf`.
- **Changes and risk trigger:** `docs/change-log.md` (CR-01 to CR-05); `docs/decision-log.md` (D-14 and D-16); `docs/status-log.md`, rows 4–5; `PLAN.md`, section 4.3.
- **T23 and T25 test evidence:** `evidence/2026-11-19/2026-11-19_test-report_t23-step5.txt`; `evidence/2026-11-19/2026-11-19_test-report_t23-step6.txt`; `evidence/2026-11-19/2026-11-19_test-report_t23-step7.txt`; `evidence/2026-11-19/2026-11-19_test-report_t25-suite.txt`; `evidence/2026-11-19/comparison.txt`; `evidence/2026-11-19/determinism.txt`.
