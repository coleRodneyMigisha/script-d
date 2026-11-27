# Defence notes: script'd

**Exam:** SYE3104 Software Project Management  
**Prepared:** 27 November 2026  
**Purpose:** Quick reference for part (g). Use the editable schedule, budget, risk register, issue log and decision log for exact figures during the defence.

## 1. Project summary

script'd is a small lecturer–student assessment and automatic-marking web application. The project was deliberately bounded around objective-question marking and the complete lecturer/student assessment workflow. The exam assesses project-management performance, decisions and learning, not product sophistication. A smaller product left time for planning, control, evidence, closure and the report.

The project used Flask, SQLite and server-rendered templates. The application is a local demonstration, not a production-hosted service. Test data is synthetic.

## 2. Decisions to explain

| Decision | Rationale | Evidence |
|---|---|---|
| Keep the product deliberately small | Protect time for the full project life cycle and the assessed PM artefacts | D-02; PLAN.md §1.5 |
| Use a deliverable-based WBS and linked schedule | Make work packages, dependencies, milestones and acceptance observable | PLAN.md §§3–4; schedule workbook |
| Track both effort and cash | Labour is unpaid, but effort still consumes capacity; cash expenditure is separately budgeted in UGX | D-05; budget workbook |
| Keep a six-hour recovery/change window | Concentrate reserve so critical-path recovery and approved changes can be managed explicitly | D-06, D-13; I-02, I-04 |
| Retain the original baseline after the lost day | Preserve the variance instead of hiding delay by shifting every date | D-13; I-02 |
| Take Sundays off and extend the working calendar to 27 Nov | Respect the non-working day while retaining 14 working days; the change was sent for lecturer approval | D-14, CR-01, D-16 |
| Add course units and self-service lecturer joining | Reflect the real multi-unit teaching model; the changes were recorded and later treated as approved | CR-03, CR-04, D-19 |
| Gate registration-based sign-up with a pre-loaded list | Avoid unrestricted role self-selection and reduce access-control risk | CR-05, D-19; tests/test_signup.py |
| Keep results hidden until lecturer release | Prevent students seeing marks before the lecturer has released them | Results tests and UAT scripts |
| Use a local, server-rendered stack | Reduce setup and integration overhead within the short individual-project window | D-07 |

## 3. Schedule and cost control

The initial baseline was 97.5 effort hours. Approved CR-02 to CR-05 were incorporated into baseline v1.1, raising BAC to 105.5 hours. The cash cost baseline is UGX 6,900, including UGX 900 contingency.

The project lost a working day on 13 November. SPI fell to 0.31. The response was to keep the baseline visible, use the six-hour recovery reserve, drop optional T28, and prioritise dependent work. SPI later recovered, but the recovery did not erase every task-date variance.

The interim 27 November EVM snapshot recorded in the status log at 13:49 EAT was PV 105.5 h, EV 91.8 h, AC 56.7 h, SPI 0.87, CPI 1.62 and EAC 65.2 h. This is an interim snapshot, not the final close-of-day result. Use the final Progress sheet and status-log row for any final figures.

The expenditure statement records UGX 1,950 actual cash against the UGX 6,900 cost baseline: UGX 1,400 printing and UGX 550 mobile data. The UGX 550 supporting-evidence reference and final reconciliation should be checked before quoting the cash figure as final.

## 4. Change control and learning

Five change requests were raised. CR-01 changed the working calendar. CR-02 added the network diagram. CR-03 introduced course units. CR-04 added lecturer add/join capability. CR-05 introduced registration-number sign-up with a pre-loaded allow-list.

A key process failure was building CR-02 and CR-03 before the lecturer's decision was fully recorded. This triggered R09. CR-04 and CR-05 followed the decision-first process. The lecturer's 20 November reply was interpreted as approving the recommended options; that interpretation and its limits are recorded in D-19.

Other useful examples:
- I-06: system testing found that guide corrections did not re-mark existing submissions. The defect was fixed and regression-tested.
- I-05: hardening found ten defects, none Critical or High, and they were fixed.
- I-09: testing found a percentage-rounding mismatch; half-up rounding was implemented and tested.
- UAT ran with Tester A, Tester B and the lecturer. Tester C did not attend.

## 5. Responses to examiner scenarios

### A. Two working days are lost before submission

1. Recalculate the remaining critical path and available float using the schedule workbook.
2. Protect the dependent closure chain: acceptance/handover, expenditure, archive verification, report export and submission.
3. Re-sequence or shorten non-critical work first. Do not remove acceptance evidence, required report sections, the editable workbooks or the evidence archive.
4. Discuss any scope reduction or date change with the lecturer, record the decision, update the schedule and communicate the revised forecast.
5. Report the resulting SPI and milestone variance honestly. Do not move baseline dates retrospectively.

### B. Printing costs double

1. Recalculate the affected budget line and total cash forecast.
2. Compare the increase with the UGX 900 contingency and the remaining budget.
3. Consider reducing print volume or using digital copies where acceptable.
4. If contingency is insufficient or the change affects the approved cost baseline, present options to the lecturer and obtain a decision before spending.
5. Record the actual payment, receipt or note, reserve draw and revised forecast in the budget and expenditure statement.

### C. The lecturer requests essay marking or paper-based assessments

1. Do not begin implementation immediately.
2. Clarify the expected workflow and acceptance criteria.
3. Estimate effort and assess schedule, cost, risk, security and quality impact.
4. Present options: reject/defer, deliver a bounded minimal version, or approve a larger extension with a revised date and baseline.
5. The lecturer decides. Record the request, impact analysis and decision in the change log and decision log before implementation.

## 6. Evidence to have open during the defence

- `PLAN.md`: charter, WBS, schedule, risk, quality and defence framework.
- `deliverables/script-d_Schedule.xlsx`: Gantt and Progress/EVM sheets.
- `deliverables/script-d_Budget.xlsx`: itemised budget and reserve log.
- `docs/issue-log.md`, `docs/change-log.md`, `docs/decision-log.md`.
- `docs/status-log.md` and both progress updates.
- `docs/lessons-learned.md`, `docs/expenditure-statement.md` and `ARCHIVE-INDEX.md`.
- UAT sheets and dated regression evidence.
- Final report and the v1.0 source revision.

## 7. Integrity reminders

- Distinguish baseline values from actuals and interim snapshots.
- Do not describe an interpreted approval as a signed approval.
- Do not claim a UAT scenario passed unless its completed sheet records Pass.
- Do not claim production readiness; this is a local academic demonstration.
- Disclose AI assistance as described in the report and project plan.
- Answer with the decision, evidence, trade-off and lesson, not just the feature built.
