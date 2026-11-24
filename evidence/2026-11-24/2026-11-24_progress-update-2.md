# Progress update #2 - script'd (Tue 24 Nov 2026)

This update covers the period Thu 19 Nov - Mon 23 Nov 2026 (status date 23 Nov close; morning position of 24 Nov also shown) and was created on day 11 (Tue 24 Nov). Update #1 covered 12 - 18 Nov.

| **Metric** | **23 Nov close** | **24 Nov morning** | **Source** |
|---|---|---|---|
| PV | 79.0 h | 86.5 h | Schedule.xlsx -> Progress |
| EV | 76.5 h | 76.5 h | as above |
| SV | -2.5 h | -10.0 h | as above |
| SPI | 0.97 | 0.88 | as above |
| AC | 38.0 h | 38.0 h | status-log row 10 (workbook 37.96 h, rounding) |
| CPI | 2.02 | 2.02 | status-log row 10 |
| Signal | GREEN | AMBER | thresholds: SPI < 0.90 = same-day action |

## 1. Schedule
- SPI recovered from 0.68 (morning of 19 Nov, update #1) to 0.97 at the 23 Nov close. Recovery plan D-13 worked: the project is back on its baseline dates.
- The 24 Nov morning figure (0.88) is low only because the day's tasks (T39 to T42, 7.0 h) are not done at the time of writing. If all four are done today, EV reaches about 83.5 h against PV 86.5 h.
- Milestones: M4 (update #1) achieved 19 Nov. M5 (baseline v1.1, T31) achieved 21 Nov (D-19). M6 is this update, on its baseline date. M7 (UAT passed and accepted) is forecast for Wed 25 Nov; M8 (submission) for Fri 27 Nov. Project end date unchanged.
- I-02 (schedule recovery) stays open: T36 did not start on its baseline date (it ran at 00:10 on 24 Nov, because of the SPM paper and exam preparation, I-07).
- T37 (hypothetical change analysis) was released (D-20): real changes CR-02 to CR-05 occurred and were approved.

## 2. Budget
- Effort: AC 38.0 h against BAC 105.5 h. CPI 2.02. 
- The estimates were generous, so CPI looks better than the real efficiency.
- Cash: UGX 550 spent to date; planned to date is UGX 12,900.
- Reserve: the 6 h change reserve was committed to the recovery plan (D-13); no draw is proposed today.

## 3. Issues
- I-01: closed (13 Nov).
- I-02: open (see section 1).
- I-03: closed 19 Nov. I-04 and I-05: closed 21 Nov.
- I-06 (Critical, closed 23 Nov): the system test (T36) found that correcting a marking-guide entry did not re-mark submissions. Fixed the same day (commit 9d479c0); 467 automated tests pass.
- I-07 (Medium, open): exams displaced T36 and T38 to 00:10 to 01:50. Both done.

## 4. Risks
- Highest scored risk: R01 - Answer variations → engine mis-marks → wrong results, O3 fails.
- R06 (exams) triggered on 23 Nov and stays active until the last exam in the week of 1 Dec.
- R08 triggered and cleared on 23 Nov. R01 occurred in a new form (I-06); score unchanged.
- R11 (testers): confirmed 3 of 3 as at today.

## 5. Changes
- CR-01 to CR-05 approved (lecturer reply of 20 Nov 08:32, read by the PM as approval, D-19). All built and tested. Baseline v1.1 issued 21 Nov (BAC 97.5 -> 105.5 h).
- No new change requests since 21 Nov.

## 6. Next steps
- Today: T40 (UAT script and sheets), T41 (final fixes, regression, release candidate), T42 (report sections (e) and (f)).
- Wed 25 Nov: T43 UAT with the lecturer and testers; T44 fixes and tag v1.0; T45 acceptance sign-off (M7); T46 expenditure statement.
- Thu 26 Nov: T47 lessons learned, T48 archive index, T49 assemble the report.
- Fri 27 Nov: T50 proofread and export, T51 defence preparation, T52 submit (M8).
- Request to the lecturer: please confirm your UAT slot on Wed 25 Nov.
