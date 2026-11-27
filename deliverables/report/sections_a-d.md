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
