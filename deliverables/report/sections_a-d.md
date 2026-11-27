# Report sections 1–5: introduction and parts (a)–(d)

**Project:** script'd  |  **Report date:** 27 November 2026  |  **Baseline:** v1.1

## 1. Introduction and project summary

script'd is a small web application in which a lecturer records the topics covered in class, builds tests, assignments and exams from topic-tagged questions, and has every student submission marked automatically against one marking guide. I planned, built and controlled it alone over 14 working days, Thursday 12 November to Friday 27 November 2026, Monday to Saturday. I do not work on Sundays, my Sabbath (D-14, CR-01).

### Application snapshots

The following screenshots were captured during system testing on 21 November 2026. They show representative lecturer and student workflows in the delivered application.

![Figure 1. Lecturer home and course dashboard.](../../evidence/2026-11-21/2026-11-21_screenshot_t33-lecturer-home-1100.png){ width=78% }

![Figure 2. Assessment builder.](../../evidence/2026-11-21/2026-11-21_screenshot_t33-builder-1100.png){ width=78% }

![Figure 3. Student assessment view.](../../evidence/2026-11-21/2026-11-21_screenshot_t33-student-assessment-1100.png){ width=78% }

![Figure 4. Results view.](../../evidence/2026-11-21/2026-11-21_screenshot_t33-results-1100.png){ width=78% }


**AI assistance disclosure.** AI assistants supported planning and documentation. Claude was used during earlier project planning and control for planning support, drafting and reviewing documents, and checking consistency across the plan, spreadsheets and logs. ChatGPT was used during final closure to reconcile project records, edit report sections and prepare the report-export workflow. These tools did not make project decisions, conduct UAT, perform the application's tests or grant stakeholder approval. I remain responsible for the implementation, evidence and accuracy of this report.

The exam judges project management rather than the product, so I kept the product small (D-02) and spent the effort on planning, control and evidence. Every artefact this report cites is in the repository or in the dated `evidence/` folder; the decision log (D-01 to D-19) records why each management choice was made.

| Item | Baseline v1.0 (14 Nov) | Baseline v1.1 (21 Nov) |
|---|---|---|
| Period | 12–27 Nov, 14 working days (CR-01 approved 16 Nov) | unchanged |
| Effort baseline (BAC) | 97.5 h | 105.5 h (CR-02 to CR-05, +8 h) |
| Management reserve | 6 h (committed to the recovery plan, D-13) | unchanged |
| Cash cost baseline | UGX 6,900 (incl. 15% contingency) | unchanged |
| Work packages | 16 | 16 (CR tasks T53–T56 sit in packages 2.2, 2.3 and 3.1) |

## 2. Project charter (part a)

The full charter is in PLAN.md section 1 and was sent to the lecturer as `docs/charter-for-approval.pdf` (Appendix A).

**Problem.** Lecturers mark every script by hand against the same marking guide. This takes many hours for each assessment and delays feedback. The topics actually taught are not recorded in one place, so setting exercises that match them is also slow.

**Justification.** An application that records course content, builds assessments from it and marks objective questions automatically cuts the marking of those questions from hours to minutes and gives students faster, consistent feedback. The project is also small enough to run through the whole project life cycle, with evidence, inside 14 working days.

**Measurable objectives.**

| # | Objective | Measure | Target date |
|---|---|---|---|
| O1 | Lecturer records course content and builds a test, assignment or exam from topic-tagged questions | All three assessment types available; manual UAT outcomes recorded | Built 16 Nov; UAT sheets returned 27 Nov with incomplete scenario markings |
| O2 | Students submit answers online before a deadline | 100% of UAT submissions stored with timestamps; late submissions blocked | 17 Nov |
| O3 | Every submission is marked automatically against one guide | 100% agreement with hand-marking on 30 submissions (objective items) | Built 18 Nov; verified 19 Nov |
| O4 | Lecturer reviews, overrides and exports results | Override and CSV export implemented and covered by automated checks; manual UAT outcomes incomplete | Built and tested 18–19 Nov |
| O5 | The full PM life cycle is run and evidenced within time and budget | All closing artefacts complete; cash ≤ UGX 6,900; effort within +10% of BAC | 27 Nov |

**Deliverables.**

- **Project management:** the charter, stakeholder register, WBS, schedule and Gantt, budget, risk register, communication plan, quality criteria, two progress updates, issue and change logs, acceptance and handover records, planned-versus-actual expenditure, lessons learned, archive index and this report.
- **Product:** script'd v1.0 (source and README), a user guide and UAT results.

**Scope boundaries.** In scope, by MoSCoW priority:

| Priority | Feature |
|---|---|
| Must | Lecturer and student roles with login and role-based access |
| Must | Course content log (topics per week) and a topic-tagged question bank: multiple choice, true/false, exact text, numeric with tolerance |
| Must | Assessment builder; student view, answer and submit before the deadline |
| Must | One marking guide per assessment; automatic marking; results per student and per question; override; CSV export |
| Should | Results dashboard; UI polish and accessibility; input validation and hardening |
| Could | Short-answer keyword marking (only if SPI ≥ 1 on 19 Nov; dropped under D-13) |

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

| ID | Stakeholder | Role | Interest and expectations | Influence / interest | Strategy |
|---|---|---|---|---|---|
| S1 | Student (me) | Accountable project manager; also analyst, developer and tester | Deliver on time with strong PM evidence | High / High | Own the plan and daily control |
| S2 | Course lecturer | Sponsor and approving stakeholder; examiner; stands in for lecturer users | Feasible scope, credible evidence, honest reporting | High / High | Manage closely |
| S3 | Head of Department | Governance and academic integrity | Policy compliance | High / Low | Keep satisfied: inform only on escalation |
| S4 | Two or three classmates | **People providing assistance**: UAT as student users | A short, clear test session | Low / Medium | Keep informed: invite by 21 Nov, brief before UAT |
| S5 | Future student users | Represented by S4 | Fair, fast results; privacy | Low / High | Keep informed through the user guide |

**Engagement plan.** The table below compares each stakeholder's current (C) and desired (D) engagement and the action that closes the gap.

| Stakeholder | Current → desired | Action |
|---|---|---|
| Lecturer | Neutral → Supportive | Ask only for decisions; send short, regular updates (baseline email 14 Nov, progress update #1 on 19 Nov, #2 on 24 Nov) |
| Head of Department | Unaware → Neutral | Contact only if an escalation is needed; none so far |
| Testers | Unaware → Supportive | Invite personally, offer a 30-minute slot and a clear script. All three confirmed on 12 Nov, so R11 fell from 6 to 2 |

The lecturer engaged mostly remotely, by WhatsApp and email. His replies have been short and fast (13 Nov 04:22, 16 Nov 08:10, 20 Nov 08:32), so the communication plan now treats WhatsApp as a working channel, confirmed by email (R05).

**Roles and responsibilities.** This is an individual project, so I hold four named roles and log hours against the role I am working in (PLAN.md section 6):

- **Project manager**
- **Business analyst**
- **Developer:** 40.5 h, 42% of the v1.0 BAC.
- **Tester:** 9 h.
- **Lecturer:** about 2 h for approvals, the change decision, UAT and acceptance.
- **Each student tester:** about 30 minutes.

| Activity | Student (PM) | Lecturer | HoD | Testers |
|---|---|---|---|---|
| Charter and scope | R/A | Approves | - | - |
| Baseline plan | R/A | I | - | - |
| Build and test | R/A | - | - | - |
| Progress updates | R/A | I | - | - |
| Change decisions | R (analyses) | A (decides) | C if major | - |
| UAT | R/A | C | - | C |
| Acceptance and handover | R | A (acceptance decision; verbal acceptance recorded) | I | - |
| Report and submission | R/A | I | - | - |

R = responsible, A = accountable, C = consulted, I = informed.

## 4. WBS, schedule and budget (part c)

### 4.1 Work breakdown structure

The WBS is deliverable-based, with three branches and **16 work packages** (minimum 8). The full dictionary, with a "done when" line and an estimate for each package, is PLAN.md section 3.1 (Appendix B).

| WBS | Work package | Tasks | Est (h) |
|---|---|---|---|
| **1** | **Project management deliverables** | | |
| 1.1 | Approved charter and scope | T01, T03, T04 | 3 |
| 1.2 | Stakeholder register and engagement plan | T05 | 1.5 |
| 1.3 | Baseline plan: WBS, schedule, budget, risk, communication, quality | T07–T11 | 4 |
| 1.4 | Evidence repository | T02, daily | 1 + daily |
| 1.5 | Control and closure records | T26, T39, T45–T48, daily | 7 + 7 recurring |
| 1.6 | Final report and defence notes | T19, T29, T42, T49–T52 | 14.5 |
| **2** | **script'd application v1.0** | | |
| 2.1 | Design pack: requirements, ERD, marking rules, wireframes | T06, T12, T13 | 5 |
| 2.2 | Accounts and access control | T14, T15, T56 (CR-05) | 5.5 + 3 |
| 2.3 | Course content and question bank | T16, T17, T54–T55 (CR-03, CR-04) | 4.5 + 4.5 |
| 2.4 | Assessment builder and student submission | T18, T20 | 6 |
| 2.5 | Marking guide and auto-marking engine | T21, T22 (T28 dropped) | 7.5 |
| 2.6 | Results, override, CSV export, dashboard | T23, T24 | 4.5 |
| 2.7 | Tested release: accuracy test, hardening, polish, system test, UAT, fixes | T25, T27, T32, T33, T36, T40, T41, T43, T44 | 19.5 |
| 2.8 | User guide and README | T38 | 2 |
| **3** | **Change management** | | |
| 3.1 | Change records: log, impact analyses, decisions | T30, T31, T37 (released), T53 (CR-02) | 5 + 0.5 |
| 3.2 | Approved change implementation (reserve) | T34, T35 | 6 (reserve) |

### 4.2 Schedule

The schedule is a linked activity list of 52 tasks plus 28 recurring control tasks, in `deliverables/script-d_Schedule.xlsx` (sheets Schedule, Gantt and Progress), with every task's predecessors, owner role, planned date and hours. PLAN.md section 4 prints the same schedule day by day (Appendix C). Each working day opens with a 15-minute risk review and closes with a 15-minute status and issue log update.

**Milestones.**

| ID | Milestone | Baseline | Actual / forecast |
|---|---|---|---|
| M0 | Charter and scope approved | Thu 12 Nov | Fri 13 Nov (I-01) |
| M1 | Baseline v1.0 frozen and sent | Fri 13 Nov | Sat 14 Nov, 19:16 (I-02) |
| M2 | Online assessment flow works | Tue 17 Nov | Wed 18 Nov (D-13) |
| M3 | Auto-marking end to end | Wed 18 Nov | Thu 19 Nov (D-13) |
| M4 | Progress update #1 sent | Thu 19 Nov | Thu 19 Nov, 14:40 |
| M5 | Change decision recorded | Fri 20 Nov | Sat 21 Nov (D-19; baseline v1.1) |
| M6 | Progress update #2 sent | Tue 24 Nov | Tue 24 Nov |
| M7 | UAT and deliverable acceptance | Wed 25 Nov | Actual Fri 27 Nov: lecturer verbally accepted deliverables (project manager's confirmation); scenario outcomes remain incomplete; repository handover is scheduled for submission |
| M8 | Project closed and submitted | Fri 27 Nov | Pending submission; planned 27 Nov, official deadline Wed 2 Dec 2026 |

**Critical path.** I marked the critical path by judgement when I built the baseline. On 16 Nov I generated an activity-on-node network with forward and backward passes (`docs/network/`, CR-02, Appendix D). It confirmed a 53-hour critical path:

T01 → T03 → T04 → T06 → T07 → T08 / T10 → T11 → T14 → T16 → T17 → T18 → T21 → T22 → T23 → T25 → T27 → T32 → T36 → T38 → T40 → T43 → T44 → T45 → T46 → T48 → T49 → T50 → T52

The CPM check also found 12 tasks whose critical-path flag was wrong. T10 had zero float but was not flagged. Eleven flagged tasks had float, from 0.5 h (T09, T12) to 21.5 h (T26, T30, T31). Baseline v1.1 corrects the flags in the plan and in the workbook. The two progress updates keep their dates because they are commitments to the lecturer, not because they lack float.

**Calendar and recovery.** I lost all of Fri 13 Nov to other commitments (I-02), and SPI fell to 0.31. I kept the baseline rather than re-baselining, so that the slip stays visible as variance, and recovered with a working plan that uses the 6-hour reserve (T34–T35) and drops the optional T28 (D-13). The Mon–Sat calendar (CR-01) moved the end date from 25 to 27 Nov, which is still before the 2 Dec submission deadline.

### 4.3 Budget

The budget is in `deliverables/script-d_Budget.xlsx` (Appendix E). Cash is planned in UGX and effort in hours, because the project's only cash costs are printing and my labour is unpaid (D-05).

| ID | Item | Qty | Unit (UGX) | Planned (UGX) | Assumption |
|---|---|---|---|---|---|
| B01 | Printing: charter for signature | 2 pages | 500 | 1,000 | Signed copy as approval evidence (not needed: email approval, D-08) |
| B02 | Printing: UAT scripts and feedback forms | 8 pages | 500 | 4,000 | 4 testers × 2 pages |
| B03 | Printing: acceptance and handover forms | 2 pages | 500 | 1,000 | For signatures |
| B04–B08 | Software, hosting, data, transport, electricity | - | 0 | 0 | Free tools; runs locally; no data, transport or separate power cost |
| B09 | Labour (own time) | 97.5 h (v1.1: 105.5 h) | 0 | 0 | Unpaid; tracked in hours |
| | **Base estimate** | | | **6,000** | |
| | Contingency (15%) | | | 900 | Reprints, extra pages, top-of-range price |
| | **Cost baseline** | | | **6,900** | |
| | Management reserve | | | 6,000 | Released only by an approved change |
| | **Total project budget** | | | **12,900** | |

The effort budget is the BAC: 90.5 h of work packages plus 7 h of recurring control tasks, 97.5 h in all, with a 6-hour reserve held as a single change window (D-06). The approved changes CR-02 to CR-05 added 8 h, so the v1.1 BAC is 105.5 h. The reserve was already committed to the recovery plan, so these changes are funded by extra hours, not from the reserve (I-04). The two formal progress updates and the subsequent status snapshots are compared in section (e); those figures are kept separate from the baseline estimates.

## 5. Risk, communication and quality (part d)

### 5.1 Risk register

Thirteen risks are scored for probability (P) and impact (I) on a 1–5 scale. Score = P × I; priority is High at 15 or more, Medium at 8–14 and Low at 7 or less. I review the register at the start of every working day and record each change in a dated risk-review log (PLAN.md section 7, Appendix F). The register below shows the scores at 21 Nov.

| ID | Risk (cause → event → effect) | P | I | Score | Priority | Response | Owner |
|---|---|---|---|---|---|---|---|
| R01 | Answer variations → engine mis-marks → wrong results | 4 | 5 | 20 | High | Mitigate: objective types only; normalise case and spaces; numeric tolerance; 30-script accuracy test; override | Student (QA) |
| R02 | One person, 14 days → tasks overrun → milestones slip | 3 | 4 | 12 | Medium | Mitigate: critical path first; daily EVM; reserve; drop Could, then Should items | Student (PM) |
| R03 | Report and evidence underestimated → weak PM marks | 1 | 5 | 5 | Low | Mitigate: draft sections as work happens; save evidence daily | Student (PM) |
| R04 | Lecturer requests a scope change → extra work | 5 | 4 | 20 | High | Accept (active): change control; reserve; trade off Could and Should items | Student (PM); lecturer decides |
| R05 | Lecturer unavailable → milestones blocked | 3 | 4 | 12 | Medium | Mitigate: book slots; accept email or WhatsApp approval; UAT by screen-share | Student (PM) |
| R06 | Illness or other coursework → lost days | 4 | 4 | 16 | High | Mitigate: reserve; afternoon working; escalate if more than a day is lost | Student (PM) |
| R07 | Student sees the guide or others' answers, or claims a role at sign-up → integrity breach | 3 | 2 | 6 | Low | Avoid: role checks on every route; access-control tests; sign-up only against a pre-loaded list | Student (Dev) |
| R08 | Laptop failure, no backup → work lost | 2 | 5 | 10 | Medium | Mitigate: push to a private remote daily | Student (Dev) |
| R09 | Scope creep or gold-plating → delay | 3 | 3 | 9 | Medium | Avoid: out-of-scope list; every idea goes to the change log first | Student (PM) |
| R10 | Personal data in evidence or test data → confidentiality breach | 2 | 4 | 8 | Medium | Avoid: synthetic data; testers named by role; redacted screenshots | Student (PM) |
| R11 | Too few UAT testers → weak validation | 1 | 2 | 2 | Low | Mitigate: invite three early; lecturer counts as a tester | Student (QA) |
| R12 | Printing price or access differs from plan | 2 | 1 | 2 | Low | Accept: 15% contingency | Student (PM) |
| R13 | Lecturer rejects the 27 Nov end date → two working days lost | 1 | 4 | 4 | Low | Mitigate: written decision requested; fallback plan to finish by 25 Nov | Student (PM) |

Figure 1 plots the same thirteen risks on a probability-impact grid, coloured by priority. Three risks sit in the High band (R01, R04 and R06); R01 and R04 score 20 and carry the most exposure.

![Figure 1: Risk register heat map, scores at 21 Nov. Each cell shows its P × I score and the risks placed there.](img/risk-heatmap.png)

Each risk also has a trigger. For example, R02 triggers when SPI falls below 0.9, R06 when more than 4 h are lost in a day, and R09 when work starts without a change-log entry. Several risks have triggered and been rescored: R02 and R06 on 14 Nov after the lost day; R09 on 16 and 17 Nov, when I built CR-02 and CR-03 before logging or deciding them; R04 on 21 Nov, when the lecturer approved four changes. Section 6 reports these responses.

### 5.2 Communication plan

| What | To | Purpose | When | Channel |
|---|---|---|---|---|
| Charter and scope approval | Lecturer | Approve a feasible scope | 12 Nov planned; done 13 Nov | Printed charter planned; done by email and WhatsApp (D-08, D-12) |
| Baseline v1.0 | Lecturer | What, when and at what cost; report the slip | 14 Nov, 19:16 | Email with spreadsheets |
| Progress updates #1 and #2 | Lecturer | Actual versus baseline schedule and budget, risks, issues | 19 Nov (sent 14:40); 24 Nov | Email (template in PLAN.md section 11.3) |
| Change requests and decisions | Lecturer | Decide each real change | When raised; decision by 21 Nov | Email; recorded in the change log |
| UAT invitation | Testers, lecturer | Book a slot; share the script | By 21 Nov | Message or email |
| UAT and acceptance | Lecturer | Evaluate UAT and decide whether to accept the deliverables | 25 Nov planned; verbal acceptance recorded 27 Nov | UAT session; verbal decision recorded with its evidence limitation |
| Escalation | Lecturer, then HoD | Blocked milestone or major risk | Within 24 h of a trigger | Email or in person |
| Daily status | Self | Control | Daily | Status log and workbook |
| Repository handover | Lecturer | Receive GitHub repository access/ownership | At final submission (T52) | Actual transfer method and acknowledgement to be recorded |
| Final submission | Examiner | Submit report, editable workbooks and evidence | Planned 27 Nov; official deadline 2 Dec | Exam submission channel |

Every message sent or received is saved in that day's evidence folder, with names, numbers and addresses redacted (R10).

### 5.3 Quality plan and acceptance criteria

A task is done only when its acceptance criteria are met and demonstrated, the code is committed with tests passing, no access-control leak exists, inputs are validated, and the documents, hours and evidence are updated (definition of done, PLAN.md section 8.1).

| Deliverable | Criterion | Target | Measured in | Result at closure review |
|---|---|---|---|---|
| Marking engine | Agreement with hand-marking (30 submissions × 10 objective items) | 100% | T25, T27 | 100% on 300 answers (19 Nov) |
| Marking engine | Same input marked twice gives the same result | 100% | T25 | Passed (19 Nov) |
| Marking engine | A guide correction re-marks every affected submission | 100% | T36 | Defect found and fixed 23 Nov; post-fix suite recorded 467 passed |
| Submission | Stored with timestamp; late submissions blocked | 100% of UAT cases | T43 | Automated checks recorded; replacement UAT scenario outcomes are incomplete |
| Access control | Student cannot open the guide, others' results or lecturer pages | 0 failures | T32 | Access matrix passed; hardening suite recorded 457 passed |
| Release | Open critical / high defects | 0 / 0 | T44 | No confirmed Critical/High issue recorded after fixes; Tester B's pre-release visibility observation remains unverified and requires controlled reproduction |
| UAT | Scripted scenarios passed | ≥ 90% first run; 100% after fixes | T43–T44 | Not established by returned sheets: 8 Pass, 0 Fail, 0 Inconclusive and 31 unmarked across 39 rows |
| Usability | Testers take and submit a test without help | ≥ 2 of 3 | T43 | Not established: lecturer circled No; Tester B did not select an overall response; Tester A's overall-feedback page was not supplied |
| Requirements | Every Must user story's criteria pass | 100% | T43 | Not established by the incomplete manual UAT outcomes |
| Report | Length and coverage | 10–15 pages; parts (a)–(g) | T49–T50 | Sections (a)–(g) drafted; final assembly, page-count check and PDF export pending |

Testing combined pytest unit tests for each marking rule, Flask test-client integration tests from creation to results, access-control tests, a hand-marked accuracy test run **before** the engine marked the same scripts, full regression after changes, and scripted UAT. The lecturer's deliverable acceptance was verbal and is recorded separately from the incomplete scenario checkboxes.

---

**Appendices referenced:**

- **A:** Charter and lecturer approval evidence, including the PM-prepared copy and the lecturer's approval messages.
- **B:** WBS dictionary.
- **C:** Schedule and Gantt.
- **D:** Network diagram and CPM table.
- **E:** Budget workbook.
- **F:** Full risk register and risk-review log.
