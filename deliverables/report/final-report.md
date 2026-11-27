## Software Project Management Report

**Course:** SYE3104 Software Project Management  
**Institution:** Uganda Christian University  
**Prepared by:** Cole Rodney Migisha  
**Project period:** 12–27 November 2026  
**Report date:** 27 November 2026  
**Baseline:** v1.1

**Submission status:** Prepared for submission. The report, editable workbooks and evidence folder are not recorded as submitted until the submission is made.

\newpage

# Table of Contents

1. Introduction and project summary
2. Project charter (part a)
3. Stakeholders, engagement and roles (part b)
4. WBS, schedule and budget (part c)
   - 4.1 Work breakdown structure
   - 4.2 Schedule
   - 4.3 Budget
5. Risk, communication and quality (part d)
   - 5.1 Risk register
   - 5.2 Communication plan
   - 5.3 Quality plan and acceptance criteria
6. Execution and control (part e)
   - How the work was run
   - Progress against the baseline
   - Issues and corrective action
   - Change control
   - UAT, release and test evidence
   - Evidence references
7. Closing (part f)
   - Acceptance
   - Handover
   - Planned versus actual
   - Lessons learned
   - Archive index
8. Defence (part g)
   - Project summary and key decisions
   - Schedule and cost control
   - Change control and learning
   - Responses to examiner scenarios
   - Evidence and defence integrity
9. Appendices and supporting evidence

\newpage

# Report sections 1–5: introduction and parts (a)–(d)

**Project:** script'd  |  **Report date:** 27 November 2026  |  **Baseline:** v1.1

## 1. Introduction and project summary

script'd is a small web application in which a lecturer records the topics covered in class, builds tests, assignments and exams from topic-tagged questions, and has every student submission marked automatically against one marking guide. I planned, built and controlled it alone over 14 working days, Thursday 12 November to Friday 27 November 2026, Monday to Saturday. I do not work on Sundays, my Sabbath (D-14, CR-01).

### Application snapshots

The following screenshots were captured on 27 November 2026 from the delivered application. They show representative lecturer and student views.

![Figure 1. Lecturer dashboard.](../../evidence/2026-11-27/lecturer01_dashboard.png){ width=78% }

![Figure 2. Lecturer results view.](../../evidence/2026-11-27/lecturer01_results.png){ width=78% }

![Figure 3. Student dashboard.](../../evidence/2026-11-27/student01_dashboard.png){ width=78% }

![Figure 4. Student calendar.](../../evidence/2026-11-27/student01_calendar.png){ width=78% }


**AI assistance disclosure.** AI assistants supported planning and documentation. Claude was used during earlier project planning and control for planning support, drafting and reviewing documents, and checking consistency across the plan, spreadsheets and logs. ChatGPT was used during final closure to reconcile project records, edit report sections and prepare the report-export workflow. These tools did not make project decisions, conduct UAT, perform the application's tests or grant stakeholder approval. I remain responsible for the implementation, evidence and accuracy of this report.

The exam judges project management rather than the product, so I kept the product small (D-02) and spent the effort on planning, control and evidence. Every artefact this report cites is in the repository or in the dated `evidence/` folder; the decision log (D-01 to D-19) records why each management choice was made.

| Item | v1.0 | v1.1 |
|---|---|---|
| Period | 12–27 Nov; 14 working days | Unchanged |
| BAC | 97.5 h | 105.5 h (+8 h; CR-02–05) |
| Reserve | 6 h; used for recovery | Unchanged |
| Cash baseline | UGX 6,900 incl. 15% contingency | Unchanged |
| WBS packages | 16 | 16; CR tasks added |

## 2. Project charter (part a)

The full charter is in PLAN.md section 1 and was sent to the lecturer as `docs/charter-for-approval.pdf` (Appendix A).

**Problem.** Lecturers mark every script by hand against the same marking guide. This takes many hours for each assessment and delays feedback. The topics actually taught are not recorded in one place, so setting exercises that match them is also slow.

**Justification.** An application that records course content, builds assessments from it and marks objective questions automatically cuts the marking of those questions from hours to minutes and gives students faster, consistent feedback. The project is also small enough to run through the whole project life cycle, with evidence, inside 14 working days.

**Measurable objectives.**

| ID | Objective | Measure / outcome |
|---|---|---|
| O1 | Lecturer manages content and creates three assessment types | Built 16 Nov; UAT marks incomplete |
| O2 | Students submit before deadline | Timestamped; late submissions blocked (17 Nov) |
| O3 | Automatic marking against one guide | 100% agreement on 30 submissions (19 Nov) |
| O4 | Lecturer reviews, overrides and exports results | Built and automated-tested 18–19 Nov; manual UAT incomplete |
| O5 | Complete PM life cycle within budget | Closure evidence; cash ≤UGX 6,900; effort ≤110% BAC (27 Nov) |

**Deliverables.**

- **Project management:** the charter, stakeholder register, WBS, schedule and Gantt, budget, risk register, communication plan, quality criteria, two progress updates, issue and change logs, acceptance and handover records, planned-versus-actual expenditure, lessons learned, archive index and this report.
- **Product:** script'd v1.0 (source and README), a user guide and UAT results.

**Scope boundaries.** In scope, by MoSCoW priority:

| Priority | Included scope |
|---|---|
| Must | Lecturer/student accounts and role access |
| Must | Weekly topics; four tagged question types |
| Must | Assessment creation and timed submission |
| Must | Marking, results, override and CSV export |
| Should | Dashboard, accessibility, validation and hardening |
| Could | Keyword marking; dropped under D-13 |

Out of scope: essay or AI marking, AI question generation, paper assessments (unless approved as a real change), OCR, LMS or single sign-on integration, plagiarism checks, notifications, production hosting and real student data. Three approved changes later widened the product scope: course units (CR-03), unit management by lecturers (CR-04) and self-registration against a list of registration numbers (CR-05). Section 6 reports them.

**Success criteria.**

1. The lecturer approves the charter (M0) and accepts the deliverables at M7. Acceptance may be verbal when accurately recorded with its date and evidence limitation.
2. All Must features are intended to pass UAT, with no open critical or high defects. The replacement sheets do not provide complete marked outcomes, so this criterion cannot be reported as fully demonstrated.
3. Marking agrees 100% with hand-marking on objective items and is deterministic.
4. The planned project finish is Friday 27 November, with final submission no later than the lecturer's Wednesday 2 December deadline.
5. Cash remains within UGX 6,900 and effort within 107 h (+10% of the v1.0 BAC).
6. Both progress updates are sent on time, and every change is handled through the change process.

**Sponsor and approving stakeholder.** The course lecturer. I am the accountable project manager.

**Key assumptions.**

- I hold all four delivery roles.
- The lecturer is available for approval, a change decision and UAT, in person or remotely.
- I can work about 6–8.5 focused hours a day, Monday to Saturday.
- Printing costs UGX 200–500 a page, planned at UGX 500.
- There are no data, transport or hosting costs. Only free tools are used on one laptop.
- Two or three classmates can test on 25 November.
- Marking is rule-based, with no external AI service.

**Approval.** The lecturer was off campus on the planned approval day (issue I-01), so I emailed the charter at 02:10 on Fri 13 Nov. He replied on WhatsApp at 04:22 that he had seen the documents and that I could proceed, with no changes. I treated this as approval of the charter as sent (D-12) and asked him to confirm it in writing in the baseline email. His email of 16 Nov 08:10, "Please go ahead. This has been approved.", gave that confirmation (D-16). M0 was therefore reached on 13 Nov, one day late.

## 3. Stakeholders, engagement and roles (part b)

**Stakeholder register.**

| ID | Stakeholder | Role | Interest | Influence / interest |
|---|---|---|---|---|
| S1 | Student | PM; analyst, developer, tester | Delivery; PM evidence | High / High |
| S2 | Lecturer | Sponsor; approver; examiner | Feasible scope; credible evidence | High / High |
| S3 | HoD | Academic governance | Policy compliance | High / Low |
| S4 | Classmates (2–3) | Student UAT testers | Clear, brief test | Low / Medium |
| S5 | Future students | End users; represented by S4 | Fair results; privacy | Low / High |

**Engagement plan.** The table below compares each stakeholder's current (C) and desired (D) engagement and the action that closes the gap.

| Stakeholder | Shift | Engagement |
|---|---|---|
| Lecturer | Neutral → Supportive | Seek decisions; updates on 14, 19, 24 Nov |
| HoD | Unaware → Neutral | Escalate only if needed; none |
| Testers | Unaware → Supportive | 30-minute script session; 3 confirmed 12 Nov; R11: 6→2 |

The lecturer engaged mostly remotely, by WhatsApp and email. His replies have been short and fast (13 Nov 04:22, 16 Nov 08:10, 20 Nov 08:32), so the communication plan now treats WhatsApp as a working channel, confirmed by email (R05).

**Roles and responsibilities.** This is an individual project, so I hold four named roles and log hours against the role I am working in (PLAN.md section 6):

- **Project manager**
- **Business analyst**
- **Developer:** 40.5 h, 42% of the v1.0 BAC.
- **Tester:** 9 h.
- **Lecturer:** about 2 h for approvals, the change decision, UAT and acceptance.
- **Each student tester:** about 30 minutes.

| Activity | PM | Lecturer | HoD | Testers |
|---|---|---|---|---|
| Charter / scope | R/A | Approves | - | - |
| Baseline / updates | R/A | I | - | - |
| Build / test | R/A | - | - | - |
| Change decisions | R | A | C* | - |
| UAT | R/A | C | - | C |
| Acceptance / handover | R | A** | I | - |
| Report / submission | R/A | I | - | - |

*For major changes. **Verbal acceptance recorded.

R = responsible, A = accountable, C = consulted, I = informed.

## 4. WBS, schedule and budget (part c)

### 4.1 Work breakdown structure

The WBS is deliverable-based, with three branches and **16 work packages** (minimum 8). The full dictionary, with a "done when" line and an estimate for each package, is PLAN.md section 3.1 (Appendix B).

| WBS | Work package | Tasks | h |
|---|---|---|---:|
| **1** | **Project management** | | |
| 1.1 | Charter and scope | T01, T03, T04 | 3 |
| 1.2 | Stakeholders and engagement | T05 | 1.5 |
| 1.3 | Baseline plan | T07–T11 | 4 |
| 1.4 | Evidence archive | T02; daily | 1 + daily |
| 1.5 | Control and closure | T26, T39, T45–48; daily | 7 + 7 recurring |
| 1.6 | Report and defence | T19, T29, T42, T49–52 | 14.5 |
| **2** | **script'd application** | | |
| 2.1 | Requirements and design | T06, T12, T13 | 5 |
| 2.2 | Accounts and access | T14, T15, T56 | 8.5 |
| 2.3 | Course content and questions | T16, T17, T54–55 | 9 |
| 2.4 | Builder and submission | T18, T20 | 6 |
| 2.5 | Marking engine (T28 dropped) | T21, T22 | 7.5 |
| 2.6 | Results and dashboard | T23, T24 | 4.5 |
| 2.7 | Test, harden and release | T25, T27, T32–33, T36, T40–41, T43–44 | 19.5 |
| 2.8 | User guide / README | T38 | 2 |
| **3** | **Change management** | | |
| 3.1 | Change records and analysis | T30–31, T37, T53 | 5.5 |
| 3.2 | Approved changes (reserve) | T34–35 | 6 |

### 4.2 Schedule

The schedule is a linked activity list of 52 tasks plus 28 recurring control tasks, in `deliverables/script-d_Schedule.xlsx` (sheets Schedule, Gantt and Progress), with every task's predecessors, owner role, planned date and hours. PLAN.md section 4 prints the same schedule day by day (Appendix C). Each working day opens with a 15-minute risk review and closes with a 15-minute status and issue log update.

**Milestones.**

| ID | Milestone | Baseline | Actual / status |
|---|---|---|---|
| M0 | Charter approved | 12 Nov | 13 Nov (I-01) |
| M1 | v1.0 issued | 13 Nov | 14 Nov, 19:16 (I-02) |
| M2 | Submission flow | 17 Nov | 18 Nov (D-13) |
| M3 | Auto-marking | 18 Nov | 19 Nov (D-13) |
| M4 | Update #1 | 19 Nov | 19 Nov, 14:40 |
| M5 | Change decision / v1.1 | 20 Nov | 21 Nov (D-19) |
| M6 | Update #2 | 24 Nov | 24 Nov |
| M7 | UAT / acceptance | 25 Nov | 27 Nov; verbal acceptance; UAT incomplete; transfer pending |
| M8 | Close / submit | 27 Nov | Pending; deadline 2 Dec 2026 |

**Critical path.** I marked the critical path by judgement when I built the baseline. On 16 Nov I generated an activity-on-node network with forward and backward passes (`docs/network/`, CR-02, Appendix D). It confirmed a 53-hour critical path:

T01 → T03 → T04 → T06 → T07 → T08 / T10 → T11 → T14 → T16 → T17 → T18 → T21 → T22 → T23 → T25 → T27 → T32 → T36 → T38 → T40 → T43 → T44 → T45 → T46 → T48 → T49 → T50 → T52

The CPM check also found 12 tasks whose critical-path flag was wrong. T10 had zero float but was not flagged. Eleven flagged tasks had float, from 0.5 h (T09, T12) to 21.5 h (T26, T30, T31). Baseline v1.1 corrects the flags in the plan and in the workbook. The two progress updates keep their dates because they are commitments to the lecturer, not because they lack float.

**Calendar and recovery.** I lost all of Fri 13 Nov to other commitments (I-02), and SPI fell to 0.31. I kept the baseline rather than re-baselining, so that the slip stays visible as variance, and recovered with a working plan that uses the 6-hour reserve (T34–T35) and drops the optional T28 (D-13). The Mon–Sat calendar (CR-01) moved the end date from 25 to 27 Nov, which is still before the 2 Dec submission deadline.

### 4.3 Budget

The budget is in `deliverables/script-d_Budget.xlsx` (Appendix E). Cash is planned in UGX and effort in hours, because the project's only cash costs are printing and my labour is unpaid (D-05).

| ID | Item | Qty | UGX/unit | Budget UGX |
|---|---|---:|---:|---:|
| B01 | Charter print | 2 pages | 500 | 1,000 |
| B02 | UAT forms | 8 pages | 500 | 4,000 |
| B03 | Handover forms | 2 pages | 500 | 1,000 |
| B04–08 | Software, hosting, data, travel, power | - | 0 | 0 |
| B09 | Labour (105.5 h) | - | 0 | 0 |
| | Base estimate | | | **6,000** |
| | 15% contingency | | | 900 |
| | Cost baseline | | | **6,900** |
| | Management reserve | | | 6,000 |
| | Total budget | | | **12,900** |

*Free/local tools; no paid services, travel or separate power cost. Labour is unpaid and tracked as effort. B01 not printed; email approval used. Reserve is released only by approved change.*

The effort budget is the BAC: 90.5 h of work packages plus 7 h of recurring control tasks, 97.5 h in all, with a 6-hour reserve held as a single change window (D-06). The approved changes CR-02 to CR-05 added 8 h, so the v1.1 BAC is 105.5 h. The reserve was already committed to the recovery plan, so these changes are funded by extra hours, not from the reserve (I-04). The two formal progress updates and the subsequent status snapshots are compared in section (e); those figures are kept separate from the baseline estimates.

## 5. Risk, communication and quality (part d)

### 5.1 Risk register

Thirteen risks are scored for probability (P) and impact (I) on a 1–5 scale. Score = P × I; priority is High at 15 or more, Medium at 8–14 and Low at 7 or less. I review the register at the start of every working day and record each change in a dated risk-review log (PLAN.md section 7, Appendix F). The register below shows the scores at 21 Nov.

| ID | Risk | P | I | Score | Level | Response | Owner |
|---|---|---:|---:|---:|---|---|---|
| R01 | Answer variation; marking error | 4 | 5 | 20 | High | Normalise; tolerance; 30-script test; override | QA |
| R02 | Solo workload; milestone slip | 3 | 4 | 12 | Med. | Critical path; daily EVM; reserve; defer low priorities | PM |
| R03 | Report/evidence under-scoped | 1 | 5 | 5 | Low | Draft progressively; save daily evidence | PM |
| R04 | Lecturer change request; extra work | 5 | 4 | 20 | High | Change control; reserve; trade-offs | PM / lecturer |
| R05 | Lecturer unavailable; blocked approval | 3 | 4 | 12 | Med. | Book slots; remote approval and UAT | PM |
| R06 | Illness/coursework; lost time | 4 | 4 | 16 | High | Reserve; afternoon work; escalate >1 day | PM |
| R07 | Guide/answer exposure; false role claim | 3 | 2 | 6 | Low | Route checks; access tests; pre-loaded users | Dev |
| R08 | Device failure; lost work | 2 | 5 | 10 | Med. | Daily private-remote push | Dev |
| R09 | Scope creep; delay | 3 | 3 | 9 | Med. | Enforce scope; log ideas before approval | PM |
| R10 | Personal data exposure | 2 | 4 | 8 | Med. | Synthetic data; role labels; redact images | PM |
| R11 | Too few UAT testers | 1 | 2 | 2 | Low | Invite 3 early; lecturer also tests | QA |
| R12 | Printing cost/access variance | 2 | 1 | 2 | Low | 15% contingency | PM |
| R13 | 27 Nov date rejected; 2 days lost | 1 | 4 | 4 | Low | Seek written decision; 25 Nov fallback | PM |

*P = probability; I = impact; PM = project manager; QA = quality assurance; Dev = developer; Med. = Medium.*

Figure 5 plots the same thirteen risks on a probability-impact grid, coloured by priority. Three risks sit in the High band (R01, R04 and R06); R01 and R04 score 20 and carry the most exposure.

![Figure 5: Risk register heat map, scores at 21 Nov. Each cell shows its P × I score and the risks placed there.](img/risk-heatmap.png)

Each risk also has a trigger. For example, R02 triggers when SPI falls below 0.9, R06 when more than 4 h are lost in a day, and R09 when work starts without a change-log entry. Several risks have triggered and been rescored: R02 and R06 on 14 Nov after the lost day; R09 on 16 and 17 Nov, when I built CR-02 and CR-03 before logging or deciding them; R04 on 21 Nov, when the lecturer approved four changes. Section 6 reports these responses.

### 5.2 Communication plan

| Communication | Recipient | Purpose / timing | Channel |
|---|---|---|---|
| Charter approval | Lecturer | Planned 12 Nov; received 13 Nov | Email + WhatsApp (D-08, D-12) |
| Baseline v1.0 | Lecturer | Scope, dates, cost; 14 Nov, 19:16 | Email + workbooks |
| Progress updates | Lecturer | Variance, risks, issues; 19 and 24 Nov | Email |
| Change decisions | Lecturer | On each request; decisions by 21 Nov | Email; change log |
| UAT invitation | Testers, lecturer | By 21 Nov; book and brief | Message/email |
| UAT / acceptance | Lecturer | Planned 25 Nov; verbal decision 27 Nov | Session; limitation recorded |
| Escalation | Lecturer, then HoD | Within 24 h of trigger | Email / in person |
| Daily status | PM | Daily control | Status log / workbook |
| Repository handover | Lecturer | At submission; transfer pending | Record method and receipt |
| Final submission | Examiner | Planned 27 Nov; deadline 2 Dec | Exam channel |

Every message sent or received is saved in that day's evidence folder, with names, numbers and addresses redacted (R10).

### 5.3 Quality plan and acceptance criteria

A task is done only when its acceptance criteria are met and demonstrated, the code is committed with tests passing, no access-control leak exists, inputs are validated, and the documents, hours and evidence are updated (definition of done, PLAN.md section 8.1).

| Deliverable | Acceptance measure | Target | Evidence / result |
|---|---|---|---|
| Marking accuracy | Match hand-marking on 30 × 10 items | 100% | 300/300 (19 Nov) |
| Determinism | Same input, same mark | 100% | Passed (19 Nov) |
| Re-marking | Guide edit updates submissions | 100% | Fixed 23 Nov; 467 tests passed |
| Submission | Timestamped; late work blocked | 100% | Automated checks; manual UAT incomplete |
| Access | No student access to guides, peers' results or lecturer pages | 0 failures | Matrix passed; 457 hardening tests passed |
| Release | Open Critical / High defects | 0 / 0 | None confirmed; Tester B visibility observation unverified |
| UAT | Scenarios passed | ≥90%; 100% after fixes | Not established: 8 Pass; 0 Fail; 0 inconclusive; 31 unmarked / 39 |
| Usability | Complete test unaided | ≥2 of 3 | Not established; feedback incomplete |
| Must requirements | Acceptance criteria passed | 100% | Not established by incomplete UAT |
| Report | 10–15 pages; parts (a)–(g) | Required | Drafted; final export pending |

Testing combined pytest unit tests for each marking rule, Flask test-client integration tests from creation to results, access-control tests, a hand-marked accuracy test run **before** the engine marked the same scripts, full regression after changes, and scripted UAT. The lecturer's deliverable acceptance was verbal and is recorded separately from the incomplete scenario checkboxes.

---

**Appendices referenced:**

- **A:** Charter and lecturer approval evidence, including the PM-prepared copy and the lecturer's approval messages.
- **B:** WBS dictionary.
- **C:** Schedule and Gantt.
- **D:** Network diagram and CPM table.
- **E:** Budget workbook.
- **F:** Full risk register and risk-review log.


# Section (e): Execution and control

## 1. How the work was run

The project was controlled against baseline v1.0, then baseline v1.1 after the lecturer's change decision was recorded on 21 November. Each working day was intended to begin with a risk review and end with a status-log update. The risk review was missed on 17 November, and the first two status rows were completed retrospectively on 14 November. The 26 November status entry was also reconstructed from the schedule workbook because substantial contemporaneous evidence was not captured. These limitations are retained in the records rather than presented as contemporaneous evidence.

No project work was completed on Friday 13 November because of other commitments (I-02). I kept the baseline visible rather than moving every date, used the six-hour recovery window (T34–T35), and dropped optional T28. This improved schedule performance, although later task-date variance remained. Sundays were not working days (D-14, CR-01).

## 2. Progress against the baseline

The two progress updates were sent to the lecturer on their planned dates. Update #1, sent on 19 November, reported the position at 18 November close. Update #2, sent on 24 November, reported the position at 23 November close and showed the 24 November morning position separately.

| Status date | PV h | EV h | AC h | SPI | CPI | Signal |
|---|---:|---:|---:|---:|---:|---|
| 13 Nov | 15.5 | 4.75 | 3.00 | 0.31 | 1.58 | Recovery |
| 14 Nov | 23.5 | 16.0 | 8.00 | 0.68 | 2.00 | Recovery |
| 18 Nov (#1) | 47.5 | 37.5 | 18.67 | 0.79 | 2.01 | Red |
| 23 Nov (#2) | 79.0 | 76.5 | 38.0 | 0.97 | 2.02 | Green |
| 24 Nov AM | 86.5 | 76.5 | 38.0 | 0.88 | 2.02 | Amber |
| 26 Nov | 100.0 | 90.0 | 54.7 | 0.90 | 1.64 | Trigger |
| 27 Nov 13:49 EAT | 105.5 | 91.8 | 56.7 | 0.87 | 1.62 | Amber |
| 27 Nov close | 105.5 | 98.0 | 67.7453 | 0.93 | 1.45 | Green |

The 18 November position showed that the recovery plan was still needed: SPI was 0.79. By 23 November close, SPI had recovered to 0.97. The 24 November morning figure of 0.88 was a partial-day position, before that day's planned tasks were complete. The 26 November close reached exactly 0.90. The 27 November 13:49 EAT snapshot fell to 0.87, below the same-day action threshold, but was superseded by the saved close-of-day Progress sheet. At 27 November close, EV was 98.0 h, AC was 67.7453 h, SPI was 0.93 and CPI was 1.45. The workbook signalled GREEN, with one task late. The earlier 13:49 figures remain an interim snapshot and are not used as the final position. The closing AC is 13.0453 h higher than the 26 November cumulative AC of 54.7 h. This is the change in cumulative actual effort between the two saved snapshots; it is not independently verified as a daily time entry.

The 24 November update noted that the estimates were generous, which makes the high CPI values look better than actual working efficiency. EVM is therefore interpreted alongside the task log, schedule variance and evidence, not as a standalone productivity measure. The six-hour reserve was committed to the recovery plan and was not available for a separate change request.

## 3. Issues and corrective action

The issue log records the events and their dispositions. The most significant were:

| Issue | Summary | Status / outcome |
|---|---|---|
| I-01 | Lecturer unavailable; approval by email/WhatsApp | Closed 13 Nov; evidence limit noted |
| I-02 | Lost day delayed critical path; reserve used; T28 dropped | Open; SPI 0.93; one task late |
| I-04 | CR-04/05 added 4.5 h after reserve use | Closed 21 Nov; built and verified |
| I-05 | 10 hardening defects (4 Medium, 6 Low) | Fixed; regression passed 21 Nov |
| I-06 | Guide edits failed to re-mark work | Fixed 23 Nov; 467 tests passed |
| I-07 | Exams shifted T36/T38 | Closed 24 Nov; tasks complete |
| I-08 | UAT confirmations incomplete | A, B and lecturer attended; C absent |
| I-09 | Half-up rounding defect | Fixed 24 Nov; 468 tests passed |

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


# Section (f): Closing

## 1. Acceptance

The replacement UAT sheets dated 27 November 2026 were received from the lecturer and two student testers. The recorded outcomes are incomplete: Tester A marked eight of eleven scenarios Pass; Tester B and the lecturer did not mark scenario outcomes. The lecturer circled **No** when asked whether they could finish without help and identified L15 as the most confusing step. Tester B reported seeing marks and percentages in the Gradebook before release. The observation requires a controlled reproduction before its cause can be confirmed.

The project manager confirms that the lecturer gave **verbal acceptance of the deliverables during the UAT on 27 November 2026**. This is the acceptance decision for the project and is recorded on that basis. The returned lecturer sheet contains feedback but no signature or written acceptance, so the verbal decision is not presented as a signed record. The scenario checkboxes remain incomplete: the sheets do not establish a complete manual UAT pass rate. Tester B's pre-release visibility observation remains documented for transparency and was not silently converted into a pass or erased by the acceptance decision. T45 is recorded Done in the saved Schedule sheet: the lecturer's verbal acceptance and preparation of the handover record are documented. The actual GitHub repository transfer remains scheduled for T52 and has not yet occurred. Evidence: `evidence/2026-11-27/2026-11-27_uat_results-summary.md` and the three v2 PDFs listed there.

## 2. Handover

The repository handover is scheduled to take place with final submission (T52). The GitHub repository has not yet been transferred to the lecturer, and no recipient acknowledgement is claimed. At submission, the actual access/ownership-transfer method, date, final repository revision and acknowledgement must be entered in `docs/handover-record.md`. The verbal acceptance recorded above is separate from this transfer.

## 3. Planned versus actual

- Effort: baseline v1.1 BAC **105.5 h**; final actual effort **67.7453 h**; CPI **1.45**; EAC **72.93 h**; VAC **32.57 h**. The final Progress sheet reports 98.0 h EV, 105.5 h PV, SPI 0.93 and one task late. The 27 November 13:49 EAT snapshot is retained as an interim reading, not the final result.
- Cash: cost baseline **UGX 6,900** (including 15% contingency); recorded actual cash **UGX 1,950**. The expenditure statement identifies UGX 1,400 UAT printing and UGX 550 mobile data. The UGX 550 mobile-data transaction dated 20 November is supported by the screenshot filed on 27 November at `evidence/2026-11-27/2026-11-27_receipt_mobile-data-UGX-550.jpeg`.
- Schedule: M7 deliverable acceptance occurred **Fri 27 Nov 2026**, based on the project manager's confirmation of the lecturer's verbal decision. M8 has **not yet been achieved** because submission and repository handover are still pending. The planned project finish was **Fri 27 Nov 2026**; the submission deadline is **Wed 2 Dec 2026**.

## 4. Lessons learned

The project experienced a one-day loss of work and recovered schedule performance through replanning, protecting critical-path tasks, using the planned reserve and dropping optional work. It also showed the importance of recording change decisions before implementation: CR-02 and CR-03 were built before the decision, while CR-04 and CR-05 followed the decision process.

Testing at different levels found different defects. Hardening, system testing and regression each contributed evidence that unit tests alone could not provide. The replacement UAT sheets also demonstrate why manual feedback must be transcribed faithfully: unmarked scenarios cannot be counted as passes, and a written observation about pre-release result visibility remains a recorded limitation even where the lecturer verbally accepts the deliverables. The lecturer's navigation feedback and the student testers' comments about calendar movement, time-zone wording and registration-number sign-up should remain documented even where no further implementation is approved.

Daily records should be completed at the end of each working day. Missing contemporaneous evidence must remain an explicit limitation rather than being reconstructed as if it had been captured at the time. The full account is in `docs/lessons-learned.md`.

## 5. Archive index

The evidence inventory and coverage limitations are documented in `ARCHIVE-INDEX.md`. It identifies the tracked dated evidence, the 17 and 26 November evidence gaps, the privacy review and the replacement UAT PDFs. T48 was completed on 27 November and is marked Done in the saved Schedule sheet. The index must be checked once more against the final submitted files at T52.


# Section (g): Defence

## 1. Project summary

script'd is a local lecturer–student assessment and automatic-marking web application. It records course topics, builds tests, assignments and exams from topic-tagged questions, accepts student submissions and marks objective questions against one marking guide. The project deliberately excludes essay marking, external AI services, LMS integration and production hosting. The product was kept small so that the individual project could demonstrate the full project-management life cycle, including planning, control, evidence, change management and closure.

The application uses Flask, SQLite and server-rendered templates. Test data is synthetic. It is an academic demonstration, not a production-hosted service.

## 2. Key decisions and their rationale

| Decision | Reason | Evidence |
|---|---|---|
| Limit product scope | Prioritise project delivery and PM evidence | D-02; PLAN §1.5 |
| Use deliverable WBS / linked schedule | Track work, dependencies and critical path | PLAN §§3–4; Schedule |
| Separate effort and cash | Show unpaid labour and UGX costs | D-05; Budget |
| Hold 6 h reserve | Recovery capacity; used after lost day | D-06, D-13; I-02, I-04 |
| Retain baseline after delay | Preserve schedule variance | D-13; I-02 |
| Keep Sundays free; extend to 27 Nov | Retain 14 working days | D-14, CR-01, D-16 |
| Add course units and lecturer add/join | Support multi-unit teaching | CR-03/04; D-19 |
| Restrict sign-up to pre-loaded IDs | Prevent role self-selection | CR-05; signup tests |
| Hide results until release | Protect result confidentiality | Results tests; UAT |
| Use local server-rendered stack | Reduce setup and integration | D-07 |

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

\newpage

# Appendices and supporting evidence

The following editable and supporting records accompany the report in the submission folder.

| Appendix | Supporting material | Repository location |
|---|---|---|
| A | Charter and lecturer approval evidence | docs/charter-for-approval.pdf; evidence/2026-11-13/; evidence/2026-11-16/ |
| B | WBS and WBS dictionary | PLAN.md, section 3 |
| C | Linked schedule, Gantt and Progress/EVM | deliverables/script-d_Schedule.xlsx |
| D | Activity-on-node network diagram and CPM table | docs/network/ |
| E | Itemised budget and reserve log | deliverables/script-d_Budget.xlsx |
| F | Risk register and risk-review records | PLAN.md, section 7 |

**Additional project records**

- Progress updates #1 and #2, with redacted email records.
- Issue log, change log, decision log and daily status log.
- UAT script, original and replacement feedback sheets, and reconciled UAT results summary.
- Dated regression, hardening, system-test and accuracy-test evidence.
- User guide, lessons-learned record, expenditure statement, handover record and archive index.
- Source code and README for the local academic demonstration.

Original unredacted email exports containing personal contact details are not included in the Git repository or submission evidence folder. The archive index records the retained evidence and its limitations.

