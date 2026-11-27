# Section (e): Execution and control

## 1. How the work was run

The project was controlled against baseline v1.0, then baseline v1.1 after the lecturer's change decision was recorded on 21 November. Each working day was intended to begin with a risk review and end with a status-log update. The risk review was missed on 17 November, and the first two status rows were completed retrospectively on 14 November. The 26 November status entry was also reconstructed from the schedule workbook because substantial contemporaneous evidence was not captured. These limitations are retained in the records rather than presented as contemporaneous evidence.

No project work was completed on Friday 13 November because of other commitments (I-02). I kept the baseline visible rather than moving every date, used the six-hour recovery window (T34–T35), and dropped optional T28. This improved schedule performance, although later task-date variance remained. Sundays were not working days (D-14, CR-01).

## 2. Progress against the baseline

The two progress updates were sent to the lecturer on their planned dates. Update #1, sent on 19 November, reported the position at 18 November close. Update #2, sent on 24 November, reported the position at 23 November close and showed the 24 November morning position separately.

| Reporting point | PV (h) | EV (h) | AC (h) | SPI | CPI | Signal |
|---|---:|---:|---:|---:|---:|---|
| 13 Nov close | 15.5 | 4.75 | 3.00 | 0.31 | 1.58 | Recovery required |
| 14 Nov close | 23.5 | 16.0 | 8.00 | 0.68 | 2.00 | Recovery active |
| 18 Nov close (update #1) | 47.5 | 37.5 | 18.67 | 0.79 | 2.01 | Red |
| 23 Nov close (update #2) | 79.0 | 76.5 | 38.0 | 0.97 | 2.02 | Green |
| 24 Nov morning (update #2) | 86.5 | 76.5 | 38.0 | 0.88 | 2.02 | Amber |
| 26 Nov close | 100.0 | 90.0 | 54.7 | 0.90 | 1.64 | At trigger boundary |
| 27 Nov, 13:49 EAT (interim) | 105.5 | 91.8 | 56.7 | 0.87 | 1.62 | Amber |
| 27 Nov close (final) | 105.5 | 98.0 | 67.7453 | 0.93 | 1.45 | Green |

The 18 November position showed that the recovery plan was still needed: SPI was 0.79. By 23 November close, SPI had recovered to 0.97. The 24 November morning figure of 0.88 was a partial-day position, before that day's planned tasks were complete. The 26 November close reached exactly 0.90. The 27 November 13:49 EAT snapshot fell to 0.87, below the same-day action threshold, but was superseded by the saved close-of-day Progress sheet. At 27 November close, EV was 98.0 h, AC was 67.7453 h, SPI was 0.93 and CPI was 1.45. The workbook signalled GREEN, with one task late. The earlier 13:49 figures remain an interim snapshot and are not used as the final position. The closing AC is 13.0453 h higher than the 26 November cumulative AC of 54.7 h. This is the change in cumulative actual effort between the two saved snapshots; it is not independently verified as a daily time entry.

The 24 November update noted that the estimates were generous, which makes the high CPI values look better than actual working efficiency. EVM is therefore interpreted alongside the task log, schedule variance and evidence, not as a standalone productivity measure. The six-hour reserve was committed to the recovery plan and was not available for a separate change request.

## 3. Issues and corrective action

The issue log records the events and their dispositions. The most significant were:

| Issue | Event and response | Outcome |
|---|---|---|
| I-01 | Lecturer was off campus for the planned approval meeting. The charter was emailed and the lecturer gave a WhatsApp go-ahead on 13 November. | Closed 13 Nov; approval channel and evidence limitation recorded |
| I-02 | No project work was completed on 13 November, delaying the early critical-path tasks. The baseline was retained; recovery used the six-hour window and dropped T28. | Recovery improved SPI to 0.93 by 27 November close, but one task remained late; the issue is retained as open pending final schedule closure |
| I-04 | CR-04 and CR-05 required additional effort after the recovery reserve had already been committed. The baseline v1.1 BAC was increased to include approved work. | Closed 21 Nov after both changes were built and verified |
| I-05 | Hardening found ten defects: four Medium and six Low. No Critical or High defect was found in that review. | Fixed and regression-tested on 21 Nov |
| I-06 | System testing found that correcting a marking-guide entry did not re-mark existing submissions. | Fixed on 23 Nov; the post-fix suite recorded 467 passing tests |
| I-07 | Exams displaced planned work, moving T36 and T38 to the early hours of 24 November. | Closed 24 Nov after both tasks were completed |
| I-08 | UAT confirmations were incomplete before the planned session. | UAT ran with Tester A, Tester B and the lecturer; Tester C did not attend |
| I-09 | Percentage rounding did not follow the documented half-up rule. | Fixed and regression-tested on 24 Nov; 468 tests passed |

I-03 was a transient test failure during T23 and was closed after subsequent test runs passed. The full issue history and evidence paths are in `docs/issue-log.md`.

## 4. Change control

Five real change requests were raised:

1. **CR-01:** Changed the working calendar to Monday–Saturday, retaining Sundays as non-working days and moving the project end date to 27 November.
2. **CR-02:** Added the activity-on-node network diagram.
3. **CR-03:** Introduced course units.
4. **CR-04:** Added lecturer ability to add and join units.
5. **CR-05:** Introduced registration-number sign-up against a pre-loaded list.

The lecturer's replies did not name each request individually. The project manager recorded the interpretation of the 16 November email for CR-01 in D-16 and the interpretation of the 20 November reply for CR-02 to CR-05 in D-19. These are documented interpretations, not represented as signed change forms. CR-02 and CR-03 were implemented before the decision was recorded, triggering R09. CR-04 and CR-05 were built after the decision. The approved changes added eight hours, increasing the effort baseline from 97.5 h to 105.5 h in baseline v1.1, issued on 21 November.

Because real changes occurred and were approved, a hypothetical change analysis was not required. T37 was released on 23 November so that an invented scenario would not be presented alongside the real change history (D-20).

## 5. UAT, release and test evidence

UAT was run on 25 November with the lecturer and two student testers; Tester C did not attend. Replacement sheets dated 27 November were subsequently received from the lecturer and both student testers and transcribed into the UAT results summary.

Across the three replacement sheets there are 39 scenario rows: eight explicitly marked Pass, none marked Fail or Inconclusive, and 31 unmarked. Tester A marked eight of eleven scenarios Pass. Tester B marked no scenario outcomes, and the lecturer marked no scenario outcomes across seventeen rows. These counts do not establish a complete manual UAT pass rate. Unmarked rows have not been treated as passes.

The lecturer's sheet records **No** in response to whether they could finish without help and identifies L15 as the most confusing step. The lecturer also provided navigation feedback. Tester B reported seeing marks and percentages in the Gradebook before release, calendar text shaking, uncertainty about time-zone wording and difficulty signing up with a registration number. The pre-release visibility observation requires controlled reproduction in a clean test state before a root cause or resolution can be claimed. These observations remain documented; no further feature work is implied.

The project manager confirms that the lecturer verbally accepted the deliverables during UAT on 27 November. This is recorded separately from the scenario results. The returned lecturer sheet has no signature or written acceptance. Verbal acceptance does not turn unmarked scenarios into passes and does not resolve Tester B's observation.

The user reported that the local regression command `python -m pytest -q` completed with **513 passed** on 27 November. The exact tested commit SHA and a standalone output file were not recorded in the supplied UAT evidence, so this is identified as a user-reported local result rather than independently linked test evidence. Automated regression results and manual UAT outcomes are separate evidence.

## 6. Evidence references

- Progress update #1: `evidence/2026-11-19/2026-11-19_progress-update-1.md` and its redacted email record.
- Progress update #2: `evidence/2026-11-24/2026-11-24_progress-update-2.md` and its redacted email record.
- Daily control and EVM: `docs/status-log.md` and `deliverables/script-d_Schedule.xlsx`, Progress sheet.
- Issues and changes: `docs/issue-log.md`, `docs/change-log.md`, `docs/decision-log.md`.
- Hardening, system test, regression and accuracy: dated test reports under `evidence/2026-11-19/`, `evidence/2026-11-21/`, `evidence/2026-11-23/` and `evidence/2026-11-24/`.
- Replacement UAT sheets and transcription: `evidence/2026-11-27/2026-11-27_uat_results-summary.md` and the three v2 PDFs.
