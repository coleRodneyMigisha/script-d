# Replacement UAT results summary

**Date on replacement sheets:** Fri 27 Nov 2026  
**Repository branch:** `build`  
**Build commit tested:** Not recorded on the supplied sheets.  
**Lecturer acceptance:** The project manager confirms that the lecturer gave verbal acceptance during the UAT on 27 Nov 2026. This is a reported verbal decision, not a signature or written confirmation in the returned sheet.  
**Source of transcribed results:** `lecturer_v2.pdf`, `student_01_v2.pdf`, and `student_02_v2.pdf` in this folder. This summary records only the responses supplied from those sheets.

## Attendance and returned sheets

| Participant | Role | Sheet received? | Attendance status | Recorded overall feedback |
|---|---|---|---|---|
| Lecturer | Lecturer | Yes | Not independently recorded | Could finish without help: **No** (circled); most confusing step: L15; no slow/unclear/visually awkward issue; other observations: N/A |
| Tester A | Student | Yes | Not independently recorded | Page 2 / overall feedback not included in the supplied PDF |
| Tester B | Student | Yes | Not independently recorded | Could finish without help: no option circled; most confusing step: S6; slow/unclear/visually awkward: Null |

A returned sheet establishes that a response form was received. It does not, by itself, establish attendance or completion of every scenario.

## Scenario counts

The lecturer sheet contains 17 scenario rows (L1–L15, including L8B and L8C). Each student sheet contains 11 scenario rows (S1–S11).

| Measure | Count |
|---|---:|
| Scenarios listed across the three sheets | 39 |
| Explicitly marked Pass | 8 |
| Explicitly marked Fail | 0 |
| Explicitly marked Inconclusive | 0 |
| Unmarked scenario rows | 31 |
| Tester A marked Pass | 8 of 11 |
| Tester A unmarked | 3 |
| Tester B marked outcomes | 0 of 11 |
| Tester B unmarked | 11 |
| Lecturer marked outcomes | 0 of 17 |
| Lecturer unmarked | 17 |

No first-run or final pass rate is calculated: the sheets do not provide a complete set of marked outcomes. Unmarked rows are not treated as passes, failures, or inconclusive results.

## Findings from the sheets

| Scenario / area | Participant | Recorded result | Observation | Disposition |
|---|---|---|---|---|
| S6, pre-release visibility | Tester B | No outcome box marked | Tester wrote: “Results show the mark and % in gradebook immediately.” | Adverse UAT observation against the expected hidden-before-release behaviour. Reproduce in a clean, isolated test state before assigning a confirmed root cause or declaring a defect fixed. |
| S9, Gradebook before/after release | Tester B | No outcome box marked | Tester wrote: “There was no before release, I could view results immediately.” | Same release-state concern. The sheet does not establish whether the assessment was already released or the test state had been reset. |
| Calendar | Tester B | No outcome box marked | “When scrolling through calendar, the words shake.” | Record as visual feedback. No pass/fail outcome was marked for S10. |
| Time-zone wording | Tester B | No outcome box marked | “Times are East Africa time or African?” | Wording / clarity feedback; no scenario outcome marked. |
| Registration | Tester B | No outcome box marked | “Went to sign up with registration number, told registration number can't be used to sign up.” | Record as a reported sign-up friction point. The sheet does not include the entered value or enough detail to diagnose the cause. |
| L15 / access to student-only pages | Lecturer | No outcome box marked | Lecturer identified L15 as the most confusing step. | Clarification needed in the test instructions or journey; no result was recorded. |
| Dashboard / navigation | Lecturer | No outcome boxes marked | Handwritten notes: remove an unnecessary menu between Home and Course page; move the relevant controls to the unit page and use the dashboard as an overall control with links to relevant pages. | Design feedback only. No implementation change is implied. |
| Overall usability | Lecturer | Scenario outcomes unmarked | “Could you finish without help?” had **No** circled. “Anything slow, unclear, or visually awkward?” was marked “NO”; other observations “N/A”. | Preserve the overall response separately from the unmarked scenario outcomes. |

Tester A explicitly marked Pass for S1, S4, S6, S7, S8, S9, S10 and S11. S2, S3 and S5 are unmarked. The supplied Tester A PDF does not include its overall-feedback page.

Tester B did not mark any scenario result. The observations at S6 and S9 are recorded as written and are not silently converted into formal Fail marks.

The lecturer did not mark any scenario result. The overall feedback and handwritten notes above are recorded separately from scenario outcomes.

## Automated regression evidence

- User-reported local result: **513 tests passed**.
- Command reported: `python -m pytest -q`.
- Exact tested commit SHA: not recorded in the supplied UAT material.
- A standalone regression output file and its timestamp were not supplied with these transcriptions.
- This automated result is separate from the manual UAT outcomes and does not resolve the Tester B release-visibility observation.

## Acceptance assessment

- Must scenarios covered by explicit marked outcomes: incomplete.
- Explicitly marked scenario outcomes: 8 Pass, 0 Fail, 0 Inconclusive.
- Unmarked scenario rows: 31.
- Critical / High open defects: cannot be determined from these sheets alone.
- Material observation requiring verification: Tester B reported seeing marks and percentages before release.
- Known usability feedback: lecturer dashboard/navigation and L15 confusion; Tester B calendar motion, time-zone wording, and registration-number sign-up.
- Scenario-outcome completeness: **Incomplete**.
- Lecturer's deliverable acceptance: **Given verbally during the UAT on 27 Nov 2026**, as confirmed by the project manager. No signed or written acceptance is present in the returned sheet.
- Overall scenario assessment: **Incomplete**, with the reported pre-release visibility observation retained for the record.

**Rationale:** The replacement sheets do not contain enough marked scenario outcomes to establish that all Must acceptance scenarios passed. Tester B's written observation about pre-release result visibility conflicts with the expected behaviour and requires a controlled reproduction. The lecturer's overall “No” response and navigation notes are feedback, not a signed acceptance decision. These sheets do not constitute formal project acceptance or handover.

## Evidence index

- Lecturer replacement sheet: `lecturer_v2.pdf`
- Tester A replacement sheet: `student_01_v2.pdf`
- Tester B replacement sheet: `student_02_v2.pdf`
- Original generated sheet sources: `2026-11-27_uat_lecturer.md`, `2026-11-27_uat_testerA.md`, `2026-11-27_uat_testerB.md`
- Automated regression result: reported by the user in the project conversation; standalone output file and tested commit SHA not supplied here.
- This summary: `2026-11-27_uat_results-summary.md`

The 25 Nov UAT evidence remains unchanged. Do not treat unmarked rows as successful or claim a signed acceptance. The lecturer's verbal acceptance is recorded from the project manager's confirmation, separately from the unmarked scenario outcomes.
