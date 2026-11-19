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

Five change requests, CR-01 to CR-05, are recorded in the change log. CR-01 concerns the move to a Monday–Saturday working calendar, with the project end date moving from 25 to 27 November so that Sundays remain non-working days. The PM treated the lecturer’s email of 16 November at 08:10 as approval of the baseline and CR-01, as recorded in D-16. Because the email did not name CR-01 explicitly, progress update #1 asked the lecturer to confirm that interpretation. The existing v1.0 baseline remains in use.

CR-02 requested an activity-on-node network diagram for the report. CR-03 requested course-unit functionality. Both were built before the lecturer’s decision, so the required decision-before-build step was missed and R09 was triggered. Both requests remain pending. CR-04, for lecturer-managed creation and joining of course units, and CR-05, for user sign-up and role assignment using registration numbers, were logged but not built. Both also remain pending a lecturer decision. No new baseline has been issued.

**[TO COMPLETE T30: add the impact analysis and the lecturer’s decisions for CR-02 to CR-05. Update the status of CR-01 if the lecturer confirms or corrects the PM’s interpretation.]**

## 5. Evidence references

- **I-01 and charter approval:** `evidence/2026-11-13/2026-11-13_approval_charter-email-to-lecturer-redacted.pdf`; `evidence/2026-11-13/2026-11-13_approval_lecturer-go-ahead-file-note.md`; `docs/issue-log.md`; `docs/decision-log.md` (D-08 and D-12).
- **Baseline and recovery plan:** `evidence/2026-11-14/2026-11-14_baseline_email-to-lecturer-redacted.pdf`; `evidence/2026-11-14/2026-11-14_baseline_v1.0-plan.pdf`; `docs/issue-log.md`; `docs/decision-log.md` (D-13 and D-14); `PLAN.md`, sections 4.3 and 5.
- **Progress and earned value:** `docs/status-log.md`, rows 2–6; `deliverables/script-d_Schedule.xlsx`, Progress sheet; `evidence/2026-11-19/2026-11-19_progress-update-1.md`; `evidence/2026-11-19/2026-11-19_email_progress-update-1_redacted.pdf`.
- **Changes and risk trigger:** `docs/change-log.md` (CR-01 to CR-05); `docs/decision-log.md` (D-14 and D-16); `docs/status-log.md`, rows 4–5; `PLAN.md`, section 4.3.
- **T23 and T25 test evidence:** `evidence/2026-11-19/2026-11-19_test-report_t23-step5.txt`; `evidence/2026-11-19/2026-11-19_test-report_t23-step6.txt`; `evidence/2026-11-19/2026-11-19_test-report_t23-step7.txt`; `evidence/2026-11-19/2026-11-19_test-report_t25-suite.txt`; `evidence/2026-11-19/comparison.txt`; `evidence/2026-11-19/determinism.txt`.
