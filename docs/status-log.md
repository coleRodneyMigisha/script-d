# Status log: script'd

The student fills one row every working evening (Mon–Sat; the student does not work Sundays, D-14) as part of the task
"Update status log + issue log". PV, EV, AC, SPI and CPI come from `deliverables/script-d_Schedule.xlsx → Progress`
with the status date set to today. Cash is the UGX spent today, and the student records the same amount in
`script-d_Budget.xlsx`. The student never edits a past row and adds any correction as a note in today's row.

| Day | Date | Tasks done (IDs) | Hours today | Cum. PV (h) | Cum. EV (h) | Cum. AC (h) | SPI | CPI | Cash today (UGX) | Blockers / issues (IDs) | Risks changed | Plan for tomorrow |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Thu 12 Nov | Risk review, T01, T02, T05 *(row filled late, on 14 Nov)* | 3 | 8 | 3.75 | 3 | 0.47 | 1.25 | 0 | I-01: lecturer off campus, so T03 became an email request (D-08); T06 not started | R05 triggered; R11 6 → 2 | Email the charter; T06 draft |
| 2 | Fri 13 Nov | T03 (lecturer's WhatsApp go-ahead, 04:22); no project work by the student *(row filled late, on 14 Nov)* | 0 | 15.5 | 4.75 | 3 | 0.31 | 1.58 | 0 | I-02: day lost to other commitments | - | Recover: T06–T13 on Sat 14 Nov |
| 3 | Sat 14 Nov | Risk review, T04, T06, T07, T08, T09, T10, T11 (baseline sent 19:16, M1), T12, T13 | 5 | 23.5 | 16 | 8 | 0.68 | 2.00 | 0 | I-01 closed; I-02 open (recovery plan D-13); CR-01 sent to lecturer, awaiting decision. **Correction:** SPI at the end of 13 Nov was 0.31 (EV 4.75 h), not ≈ 0.37 as first estimated in I-02 | R02 16 → 20; R06 12 → 16; R05 back to 12; R08 triggered and cleared; R13 new (12) | Mon 16 Nov: T14, T15, T16 |
| 4 | Mon 16 Nov | Risk review, T14, T15, T16 (recovery-plan day 1 done in full); unplanned: network diagram (CR-02) | 3.5 | 31.5 | 24 | 11.5 | 0.76 | 2.09 | 0 | I-02 open: SPI 0.76 is still below 0.80 but recovering (0.68 → 0.76); back on baseline dates planned for 23 Nov. CR-01: no reply yet. CR-02 logged (diagram built before logging). **Note:** Cum. AC includes 0.5 h on CR-02, which has no schedule row, so `Progress` shows AC 11.0 h | R08 triggered and cleared (pushed); R09 triggered (CR-02); others unchanged | Tue 17 Nov: T17, T18; follow up CR-01 with the lecturer (R13 trigger date) |
| 5 | Tue 17 Nov | T17, T18 (recovery-plan day 2: both build tasks done); unplanned: CR-03 course units (built), CR-04 and CR-05 (logged, not built). Risk review not done today | 2 | 40 | 29.5 | 13.5 | 0.74 | 2.19 | 0 | I-02 open: SPI 0.74 (0.76 → 0.74, because the day's plan was 8.5 h and 5.5 h of tasks were finished). CR-01: the PM reads the lecturer's email of 16 Nov 08:10 as approving the baseline and CR-01 as well as the charter (D-16); the email does not name CR-01, so confirm on 19 Nov. CR-02 to CR-05 came later and stay pending. **Notes:** the 2 h for the day is the PM's own figure and covers T17, T18 and CR-03; it is split 1 h each on T17 and T18 in the schedule because the tasks were not timed separately. Cum. AC includes 0.5 h on CR-02, so `Progress` shows AC 13.0 h | R09 triggered again (CR-03 built before the decision); others unchanged | Wed 18 Nov: T20, T21, T22 (M2 forecast); risk review; confirm D-16 with the lecturer on 19 Nov |
| 6 | Wed 18 Nov | T20: student submission flow and validation; T21: marking-guide creation, publish validation, lecturer guide page and versioned corrections; T22: pure deterministic marking engine, immediate marking on submission and re-marking hook | 5.17 | 47.5 | 37.5 | 18.67 | 0.79 | 2.01 | 0 | None. T20–T22 automated tests pass; 175 tests pass in the full suite. I-02 open: SPI 0.74 → 0.79, still below 0.80. **Note:** EV = 29.5 h + T20 3 h + T21 2 h + T22 3 h; PV is the Progress sheet's figure at status date 18 Nov; Cum. AC is 13.5 h + 5.17 h. D-17 logged | R02 20 → 4 (P 1); R06 16 → 12 (P 3); R11 6 → 2 (P 1) (PM's review); R07: ownership protection, guide confidentiality and automatic marking implemented and tested, and the Dev now works through each day's task guide to learn the inner workings (P stays 2) | Thu 19 Nov: risk review, progress update #1, T23 results and T25 accuracy-test preparation |
| 7 | Thu 19 Nov | R07, T23, T25, T26, T29 | 4.78 | 55.5 | 46.0 | 23.5 | 0.83 | 1.96 | 0 | I-02 open: SPI improved to 0.83, but remains below the 0.9 recovery trigger; five tasks remain late | R02 4 → 12 (P 1 → 3; priority Low → Medium) | Fri 20 Nov: T27; continue recovery plan |
| 8 | Fri 20 Nov | T24, T31 | 1.47 | 63.0 | 54.3 | 25.9 | 0.86 | 2.09 | 550 | None | R06 12→16; R03 15→5 | T33 |
| 9 | Sat 21 Nov | | | | | | | | | | | |
| 10 | Mon 23 Nov | | | | | | | | | | | |
| 11 | Tue 24 Nov | | | | | | | | | | | |
| 12 | Wed 25 Nov | | | | | | | | | | | |
| 13 | Thu 26 Nov | | | | | | | | | | | |
| 14 | Fri 27 Nov | | | | | | | | | | | |

Example of a filled row (format only, not real data):
`| 1 | Thu 12 Nov | T01, T02, T03 | 6.5 | 8.0 | 6.0 | 6.5 | 0.75 | 0.92 | 1,000 | I-01 lecturer meeting moved to 14:00 | R05 3→2 | T04–T06 |`
