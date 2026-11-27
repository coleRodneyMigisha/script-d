# Section (g): Defence

## 1. Project summary

script'd is a local lecturer–student assessment and automatic-marking web application. It records course topics, builds tests, assignments and exams from topic-tagged questions, accepts student submissions and marks objective questions against one marking guide. The project deliberately excludes essay marking, external AI services, LMS integration and production hosting. The product was kept small so that the individual project could demonstrate the full project-management life cycle, including planning, control, evidence, change management and closure.

The application uses Flask, SQLite and server-rendered templates. Test data is synthetic. It is an academic demonstration, not a production-hosted service.

## 2. Key decisions and their rationale

| Decision | Rationale and trade-off | Evidence |
|---|---|---|
| Keep the product deliberately small | Protect time for the full project life cycle and the assessed management artefacts rather than maximise product features | D-02; PLAN.md §1.5 |
| Use a deliverable-based WBS and linked schedule | Make work packages, dependencies, milestones and the critical path visible and measurable | PLAN.md §§3–4; Schedule workbook |
| Track effort separately from cash | Labour is unpaid but still consumes capacity; cash expenditure is separately budgeted in UGX | D-05; Budget workbook |
| Keep a six-hour recovery/change window | Provide a defined response to schedule loss and approved changes; the window was committed to recovery after the lost working day | D-06, D-13; I-02, I-04 |
| Retain the original baseline after the lost day | Preserve schedule variance instead of hiding it by shifting all baseline dates | D-13; I-02 |
| Take Sundays off and extend the working calendar to 27 Nov | Respect the established non-working day while retaining 14 working days; the calendar change was submitted to the lecturer | D-14, CR-01, D-16 |
| Add course units and lecturer add/join capability | Reflect the real multi-unit teaching model; the changes were recorded and later treated as approved | CR-03, CR-04, D-19 |
| Gate registration-based sign-up with a pre-loaded list | Avoid unrestricted role self-selection and reduce access-control risk | CR-05, D-19; signup tests |
| Keep results hidden until lecturer release | Protect result confidentiality until the lecturer chooses to release them | Results tests and UAT script |
| Use a local, server-rendered stack | Reduce setup and integration overhead within the short individual-project window | D-07 |

## 3. Schedule and cost control

The initial effort baseline was 97.5 h. Approved CR-02 to CR-05 were incorporated into baseline v1.1, raising the budget at completion (BAC) to 105.5 h. The cash cost baseline was UGX 6,900, including UGX 900 contingency.

The project lost a working day on 13 November. SPI fell to 0.31. The response was to keep the baseline visible, use the six-hour recovery window, drop optional T28 and prioritise dependent work. SPI later recovered to 0.97 at 23 November close. It then fell to 0.90 on 26 November. The 27 November 13:49 EAT interim snapshot showed 0.87, but the saved close-of-day Progress sheet recorded EV 98.0 h, AC 67.7453 h, SPI 0.93, CPI 1.45, EAC 72.93 h, ETC 5.18 h and VAC 32.57 h. The final workbook signal was GREEN, with one task late. The interim snapshot is retained as an earlier reading, not the final result.

The expenditure statement records UGX 1,950 actual cash against the UGX 6,900 cost baseline: UGX 1,400 for UAT printing and UGX 550 for mobile data. The UGX 550 mobile-data transaction dated 20 November is supported by the screenshot filed on 27 November at `evidence/2026-11-27/2026-11-27_receipt_mobile-data-UGX-550.jpeg`.

## 4. Change control and learning

Five change requests were raised:

1. **CR-01:** Changed the working calendar.
2. **CR-02:** Added the network diagram.
3. **CR-03:** Introduced course units.
4. **CR-04:** Added lecturer add/join capability.
5. **CR-05:** Introduced registration-number sign-up against a pre-loaded list.

A process failure occurred when CR-02 and CR-03 were built before the lecturer's decision was recorded, triggering R09. CR-04 and CR-05 followed the decision-first process. The lecturer's 20 November reply was interpreted as approving the recommended options; that interpretation and its limits are recorded in D-19.

Testing at different levels found defects that unit tests alone did not reveal. I-06 was found in system testing: correcting a marking-guide entry did not re-mark existing submissions. It was fixed and regression-tested. I-05 recorded ten hardening defects, none Critical or High. I-09 corrected percentage rounding to the documented half-up rule.

## 5. Responses to examiner scenarios

### A. Two working days are lost before submission

1. Recalculate the remaining critical path and available float using the Schedule workbook.
2. Protect the dependent closure chain: report assembly, proofreading and export, and submission.
3. Re-sequence or shorten non-critical work first. Do not remove required report sections, acceptance evidence, editable workbooks or the evidence archive.
4. Discuss any scope reduction or date change with the lecturer, record the decision, update the schedule and communicate the revised forecast.
5. Report the resulting SPI and milestone variance honestly. Do not move baseline dates retrospectively.

### B. Printing costs double

1. Recalculate the affected budget line and total cash forecast.
2. Compare the increase with the UGX 900 contingency and the remaining budget.
3. Consider reducing print volume or using digital copies where acceptable.
4. If contingency is insufficient or the approved cost baseline is affected, present options to the lecturer and obtain a decision before spending.
5. Record the actual payment, receipt or note, reserve draw and revised forecast in the Budget workbook and expenditure statement.

### C. The lecturer requests essay marking or paper-based assessments

1. Do not begin implementation immediately.
2. Clarify the requested workflow and acceptance criteria.
3. Estimate effort and assess schedule, cost, risk, security and quality impact.
4. Present options: reject or defer, deliver a bounded minimum version, or approve a larger extension with a revised date and baseline.
5. The lecturer decides. Record the request, impact analysis and decision in the change log and decision log before implementation.

## 6. Evidence to have available

- `PLAN.md`: charter, WBS, schedule, risk, quality and defence framework.
- `deliverables/script-d_Schedule.xlsx`: Gantt and Progress/EVM sheets.
- `deliverables/script-d_Budget.xlsx`: itemised budget and reserve log.
- `docs/issue-log.md`, `docs/change-log.md` and `docs/decision-log.md`.
- `docs/status-log.md` and both progress updates.
- `docs/lessons-learned.md`, `docs/expenditure-statement.md` and `ARCHIVE-INDEX.md`.
- UAT sheets and dated regression evidence.
- The final report and the v1.0 source revision.

## 7. Defence integrity

Distinguish baseline values from actuals and interim snapshots. Do not describe an interpreted approval as a signed approval. Do not claim a UAT scenario passed unless its completed sheet records Pass. The lecturer's verbal deliverable acceptance is recorded separately from the incomplete scenario outcomes and the pending repository handover. Do not claim production readiness. Disclose AI assistance as described in the report and project plan. Answer with the decision, evidence, trade-off and lesson, not only the feature built.
