# script'd Project Management Plan

| Field | Value |
|---|---|
| Project | **script'd**: lecturer–student assessment & auto-marking web app |
| Exam | SYE3104 Software Project Management, practical (40 marks), individual |
| Duration | **Thu 12 Nov 2026 – Fri 27 Nov 2026: 14 working days, Monday–Saturday** (Sundays are not worked: Sabbath, D-14). Week 1 = 12–19 Nov, Week 2 = 20–27 Nov. Submission deadline **Wed 2 Dec 2026** (announced by the lecturer in class before 12 Nov). End date 27 Nov approved with CR-01 (D-16) |
| Document version | **Baseline v1.1, issued Sat 21 Nov 2026** (T31, M5; D-19): approved changes CR-02 to CR-05 added as T53–T56 and the CP column corrected (section 4.4). Baseline v1.0 was frozen Sat 14 Nov 2026 (M1, planned Fri 13 Nov; one day late, I-02). Changes from here only through change control (section 10); the recovery plan (section 4.3) is a working plan, not a re-baseline |
| Project manager (accountable) | Student |
| Sponsor / approving stakeholder | Course lecturer |
| Editable schedule | `deliverables/script-d_Schedule.xlsx` (Schedule, Gantt, Progress/EVM) |
| Editable budget | `deliverables/script-d_Budget.xlsx` (Budget, Reserve log) |
| Evidence | `evidence/` (dated folders, see section 13.5) |
| Daily tracker | `task` planner; every task's notes start with `SPM-Project` |
| WBS tracker | Trello board "script'd: SYE3104 project (WBS)" in the *SPM Project: Script'd* workspace: one card per work package, task checklists with due dates, milestone cards (from 14 Nov; `tools/trello_board.py`) |

**Working method:** the risk register is reviewed each morning, and the day's rows are opened in [section 4](#4-schedule-day-by-day) and works critical-path (CP) tasks first, ticking them in the planner. Each evening the yellow cells are filled in `script-d_Schedule.xlsx`, adds a status-log row and any issue-log entries, and saves evidence in that day's `evidence/YYYY-MM-DD/` folder.

---

## 0. Exam requirements → where this plan answers them

The exam says assessors judge **project management performance, documented decisions and learning, not product
sophistication**, and that completing a complex software product is not expected. The product scope below is
deliberately small for that reason; about 30% of the hours go to PM documents, evidence and the report.

| Exam part | Marks | Required | Where in this plan | Evidence produced |
|---|---|---|---|---|
| (a) Charter | 4 | Problem/opportunity, justification, measurable objectives, deliverables, scope boundaries, success criteria, sponsor, key assumptions | section 1 | Signed/approved charter (T03–T04) |
| (b) Stakeholders | 3 | Stakeholder register, engagement plan, roles & responsibilities incl. helpers and own accountable role | section 2 | Register, engagement matrix, RACI |
| (c) WBS, schedule, budget | 9 (WBS 3, schedule 4, budget 2) | Deliverable-based WBS ≥ 8 work packages; linked schedule/Gantt with dependencies & milestones; itemised budget with contingency & assumptions | section 3, section 4, section 5, section 12 | `script-d_Schedule.xlsx`, `script-d_Budget.xlsx` |
| (d) Risk, comms, quality | 5 | Risk register ≥ 5 risks (P, I, priority, response, owner); communication plan; measurable quality/acceptance criteria | section 7, section 8, section 9 | Risk register + review log |
| (e) Execution & control | 7 | Execute with dated evidence; **2 progress updates** vs baseline schedule & budget; issue log; actual changes, or a **clearly labelled hypothetical** change | section 10, section 11 | Progress updates #1 (19 Nov) & #2 (24 Nov), issue log, change log |
| (f) Closing | 6 | Acceptance evidence, handover record, planned vs actual expenditure, lessons learned, archive index, status of payments/purchases/agreements | section 13 | Closure pack (T45–T48) |
| (g) Defence | 6 (evidence 4, response 2) | Explain key decisions; respond to examiner-proposed delay, cost increase or scope change | section 15 | Defence notes (T51) |
| Submission | - | Report PDF ~10–15 pages excl. appendices; editable schedule & budget files; folder of dated evidence; personal info confidential | section 14 | Planned for 27 Nov (M8); submission remains pending, official deadline Wed 2 Dec 2026 |

### 0.1 Integrity rules for this project
1. **All approvals are real.** The lecturer approves the charter (12 Nov), receives the baseline (13 Nov), decides on any change, and gives the deliverable-acceptance decision. Acceptance may be verbal when accurately recorded with its date, context and evidence limitation; never present it as a signature. Nothing is role-played or back-dated.
2. **Changes are recorded as they actually happen**: who raised them, when and how. If no real change happens by Mon 23 Nov, a **clearly labelled HYPOTHETICAL** change analysis is written instead (T37) and never presents a planned scenario as a real event.
3. **Pre-period work is disclosed.** This plan was first drafted on 11 Nov 2026, the day before the project period. The drafts are kept in `evidence/2026-11-11/` and the report says so.
4. **AI assistance.** AI assistants supported planning and documentation. Claude was used during earlier project planning and control for planning support, drafting and reviewing documents, and checking consistency across the plan, spreadsheets and logs. ChatGPT was used during final closure to reconcile project records, edit report sections and prepare the report-export workflow. These tools did not make project decisions, conduct UAT, perform the application's tests or grant stakeholder approval. All decisions and approvals are genuine; the student remains responsible for the implementation, evidence and accuracy of the submitted work. The report discloses AI use in line with the UCU examination guidelines (exam instruction 1).
5. **No personal data.** Test data is synthetic; UAT testers are identified by role (e.g. "Tester A") in the report; no student numbers, phone numbers or photos of faces in evidence.

---

## 1. Project charter

### 1.1 Problem / opportunity
Lecturers mark every test, assignment and exam script by hand against the same marking guide, which takes many
hours for each assessment and delays feedback. The topics actually covered in class are not recorded in one place,
so setting exercises that match what was taught is also slow.

### 1.2 Justification
A small web app that records course content, builds assessments from it, and marks every submission automatically
against one marking guide would cut the lecturer's marking time for objective questions to minutes and give
students faster, consistent feedback. The project is also a bounded, 14-working-day vehicle for demonstrating the full
project management life cycle, as the exam requires.

### 1.3 Measurable objectives
| # | Objective | Measure | By |
|---|---|---|---|
| O1 | Lecturer can record course content and build a test, assignment or exam from topic-tagged questions | All 3 assessment types created from recorded topics during UAT | Mon 16 Nov (built), Wed 25 Nov (UAT) |
| O2 | Students can submit answers online before a deadline | 100% of UAT submissions stored with timestamps; late submissions blocked | Tue 17 Nov |
| O3 | Every submission is marked automatically against one marking guide | Objective items: **100%** agreement with hand-marking on a 30-submission test set | Wed 18 Nov (built), Thu 19 Nov (verified) |
| O4 | Lecturer can review, override and export results | Override and CSV export pass UAT | Wed 18 Nov |
| O5 | Student can run and evidence the full PM life cycle within 14 working days and within budget | All artefacts in section 13.2 complete; cash spend ≤ UGX 6,900 cost baseline; effort within +10% of 97.5 h | Fri 27 Nov |

### 1.4 Deliverables
**Project management:** charter; stakeholder register & engagement plan; WBS; schedule/Gantt; budget; risk register;
communication plan; quality & acceptance criteria; 2 progress updates; issue log; change log; acceptance record;
handover record; planned vs actual expenditure; lessons learned; archive index; final report (PDF).
**Product:** script'd web app v1.0 (source + README), user guide, UAT results.

### 1.5 Scope boundaries
**In scope (MoSCoW)**

| Priority | Feature |
|---|---|
| Must | Two roles, lecturer and student, with login and role-based access |
| Must | Course content log: topics covered per week |
| Must | Question bank tagged by topic: MCQ, true/false, exact text, numeric (with tolerance) |
| Must | Assessment builder: test, assignment or exam, built from topics |
| Must | Student flow: view, answer, submit before the deadline |
| Must | One marking guide per assessment; automatic marking of every submission |
| Must | Results per student and per question; lecturer override; CSV export |
| Should | Simple results dashboard (per-question and per-topic averages) |
| Should | UI polish & accessibility pass; input validation and hardening |
| Could | Short-answer keyword marking with partial credit (only if SPI ≥ 1 on 19 Nov) |

**Out of scope:** essay/AI marking; AI question generation; paper/hard-copy assessments (unless added through a
real, approved change); OCR scanning; LMS/SSO integration; plagiarism checks; notifications; hosting/production
deployment (runs locally); real student data.

### 1.6 Success criteria
1. Lecturer approves the charter (M0) and accepts the deliverables at M7. Acceptance may be verbal if the decision is accurately recorded with its date, context and evidence limitation; do not represent verbal acceptance as a signature.
2. All **Must** features pass UAT; 0 open critical/high defects at release.
3. Marking accuracy: 100% agreement on objective items; results deterministic.
4. Delivered and submitted by Fri 27 Nov 2026.
5. Cash spend within the UGX 6,900 cost baseline (contingency included); effort ≤ 107 h (+10% of 97.5 h).
6. Two progress updates sent on time; every change (real or hypothetical) documented through the change process.

### 1.7 Key assumptions
- A1. Individual project: the PM, analyst, developer and tester roles are covered within the individual project (exam requires individual work).
- A2. The lecturer is available for approval on 12 Nov, a change decision on 20 Nov if needed, and UAT/acceptance on 25 Nov (in person or by email).
- A3. About 6–8.5 focused hours per working day, Monday to Saturday; no work on Sundays (D-14).
- A4. Printing costs UGX 200–500 per page (quoted planning range); planned at 500. No data-bundle, transport or hosting costs.
- A5. Free tools only (Python, Flask, SQLite, Git, LibreOffice); one laptop.
- A6. 2–3 classmates can act as student testers on 25 Nov.
- A7. Marking is rule-based (deterministic); no external AI service.

### 1.8 Constraints
Fixed window of 14 working days (Mon–Sat; **no work on Sundays**, the established Sunday non-working day, D-14), ending Fri 27 Nov subject to CR-01, and in any case before the submission deadline of Wed 2 Dec; individual; no paid tools; report ~10–15 pages; evidence must be dated and free of personal data.

### 1.9 Approval
| Role | Decision | Date | Evidence |
|---|---|---|---|
| Course lecturer (sponsor) | ☑ Approved (go-ahead to proceed; no changes requested) | Fri 13 Nov 2026, 04:22 (WhatsApp reply to the emailed charter) | `evidence/2026-11-13/2026-11-13_approval_lecturer-go-ahead-file-note.md` (+ screenshot) |
| Student (project manager) | Prepared | 11 Nov 2026 (draft), 12 Nov 2026 (final) | - |

---

## 2. Stakeholder register & engagement plan

### 2.1 Stakeholder register
| ID | Stakeholder | Role | Interest / expectations | Influence | Interest | Strategy |
|---|---|---|---|---|---|---|
| S1 | Student | **Accountable project manager**; also analyst, developer, tester | Deliver on time; strong PM evidence | High | High | Own plan and daily control |
| S2 | Course lecturer | Sponsor and approving stakeholder; examiner; represents lecturer users | Feasible scope, credible evidence, honest reporting | High | High | **Manage closely** |
| S3 | Head of Department | Governance; academic integrity | Policy compliance | High | Low | **Keep satisfied**: inform only if escalation is needed |
| S4 | Classmates acting as testers (2–3) | **People providing assistance**: UAT as student users | Short, clear test session | Low | Medium | **Keep informed**: invite by 21 Nov, brief before UAT |
| S5 | Students (future end users) | Represented by S4 in UAT | Fair, fast results; privacy | Low | High | Keep informed via user guide |

### 2.2 Engagement assessment (C = current, D = desired)
| Stakeholder | Unaware | Resistant | Neutral | Supportive | Leading | Action to close the gap |
|---|---|---|---|---|---|---|
| Lecturer | | | C | D | | Hold approval meeting 12 Nov; send short, regular updates; ask only for decisions |
| HoD | C | | D | | | Mention only in escalation; take no action unless needed |
| Testers | C | | | D | | Invite personally; offer 30-minute slot; give clear script |
| Project manager | | | | | C / D | - |

### 2.3 Roles & responsibilities (RACI)
R = Responsible, A = Accountable, C = Consulted, I = Informed

| Activity / deliverable | Project manager | Lecturer | HoD | Testers |
|---|---|---|---|---|
| Charter & scope | R/A | Approves | - | - |
| Plan baseline (WBS, schedule, budget, risks) | R/A | I (receives) | - | - |
| Build & test product | R/A | - | - | - |
| Progress updates | R/A | I | - | - |
| Change decisions | R (analyses) | A (decides) | C if major | - |
| UAT | R/A | C (participates) | - | C (participate) |
| Acceptance & handover | R | A (signs) | I | - |
| Report & submission | R/A | I | - | - |

---

## 3. Work Breakdown Structure (deliverable-based)

```
script'd project
├── 1  Project management deliverables
│   ├── 1.1 Approved charter & scope                 (T01, T03, T04)
│   ├── 1.2 Stakeholder register & engagement plan   (T05)
│   ├── 1.3 Baseline plan: WBS, schedule, budget, risk, comms, quality   (T07–T11)
│   ├── 1.4 Evidence repository                      (T02, daily)
│   ├── 1.5 Control & closure records: progress updates, issue/change/status logs, acceptance, handover, expenditure, lessons, archive index   (T26, T39, T45–T48, daily)
│   └── 1.6 Final report & defence notes             (T19, T29, T42, T49–T52)
├── 2  script'd application v1.0
│   ├── 2.1 Design pack: requirements, ERD, marking rules, wireframes   (T06, T12, T13)
│   ├── 2.2 Accounts & access control                (T14, T15)
│   ├── 2.3 Course content & question bank           (T16, T17)
│   ├── 2.4 Assessment builder & student submission  (T18, T20)
│   ├── 2.5 Marking guide & auto-marking engine      (T21, T22, T28 optional)
│   ├── 2.6 Results, override, CSV export & dashboard (T23, T24)
│   ├── 2.7 Tested release: accuracy test, hardening, polish, system test, UAT, fixes   (T25, T27, T32, T33, T36, T40, T41, T43, T44)
│   └── 2.8 User guide & README                      (T38)
└── 3  Change management
    ├── 3.1 Change records: change log, impact analyses, decisions (real), or labelled hypothetical analysis   (T30, T31, T37)
    └── 3.2 Approved change implementation (reserve; used only if a real change is approved)   (T34, T35)
```

**16 work packages** (exam minimum: 8).

### 3.1 WBS dictionary
| WBS | Work package | Acceptance / done when | Est (h) |
|---|---|---|---|
| 1.1 | Approved charter & scope | Lecturer's approval recorded (signed copy, email or message). **Complete 13 Nov** (WhatsApp go-ahead, I-01, D-12) | 3 |
| 1.2 | Stakeholder register & engagement plan | section 2 complete; testers confirmed | 1.5 |
| 1.3 | Baseline plan | Spreadsheets and sections 3–9 reviewed; baseline v1.0 sent to lecturer | 4 |
| 1.4 | Evidence repository | Dated folder per working day; index current | 1 + daily |
| 1.5 | Control & closure records | 14 status-log rows, 2 progress updates, issue/change logs, closure pack complete | 7 + 7 recurring |
| 1.6 | Final report & defence | PDF of 10–15 pages + appendices; defence notes | 14.5 |
| 2.1 | Design pack | Requirements (`docs/requirements.md`, done 14 Nov); ERD, marking rules, wireframes reviewed against them | 5 |
| 2.2 | Accounts & access | Role checks covered by tests | 5.5 |
| 2.3 | Content & question bank | 4 question types tagged by topic | 4.5 |
| 2.4 | Builder & submission | 3 assessment types; deadline enforced | 6 |
| 2.5 | Marking engine | All rules unit-tested; deterministic; (keywords optional) | 7.5 (incl. 2.5 optional T28) |
| 2.6 | Results & dashboard | Override, CSV, dashboard work | 4.5 |
| 2.7 | Tested release | Accuracy 100% objective; 0 critical/high defects; UAT passed | 19.5 |
| 2.8 | User guide & README | A new user can follow it unaided | 2 |
| 3.1 | Change records | Every change logged with impact and decision, or hypothetical analysis labelled | 5 |
| 3.2 | Change implementation | Only if approved: built, verified, regression-tested | 6 (reserve) |

### 3.2 Completed before the period
This plan was drafted, both spreadsheets and the one-page charter for approval on **11 Nov 2026**. Between
12 and 14 Nov they were **reviewed and corrected**, and the lecturer **approved** the charter on 13 Nov; none was
rewritten.

---

## 4. Schedule (day by day)

The editable, linked version is `deliverables/script-d_Schedule.xlsx` (sheets Schedule and Gantt). **CP** = critical
path (★ Focus in the planner). Every working day starts with a **risk register review** and ends with a **status log + issue log update** (15 min each). **No project work is done on Sundays (15 and 22 Nov; D-14).** The lecturer meeting time (T03) is a placeholder until the lecturer agrees a slot.

| Day | Date | ID | Phase | Task | Est (h) | Owner | Depends on | CP | Milestone |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Thu 12 Nov | T01 | INIT | Review & print one-page charter + scope proposal for lecturer | 1 | PM | - | **Yes** |  |
|  |  | T02 | INIT | Set up git repo + dated evidence folder; save planning drafts as evidence | 1 | PM | - | - |  |
|  |  | T03 | INIT | Lecturer approval meeting: charter & feasible scope | 1 | PM; Lecturer approves | T01 | **Yes** | **M0** |
|  |  | T04 | INIT | Apply lecturer feedback to charter; file approval evidence | 1 | PM | T03 | **Yes** |  |
|  |  | T05 | INIT | Stakeholder register & engagement plan; confirm helpers (UAT testers) | 1.5 | PM | T03 | - |  |
|  |  | T06 | PLAN | Requirements: user stories & acceptance criteria | 2 | BA | T04 | **Yes** |  |
| 2 | Fri 13 Nov | T07 | PLAN | Review deliverable-based WBS + dictionary (>=8 work packages) | 1 | PM | T06 | **Yes** |  |
|  |  | T08 | PLAN | Review Gantt schedule in spreadsheet: dependencies, milestones, critical path | 1 | PM | T07 | **Yes** |  |
|  |  | T09 | PLAN | Confirm itemised budget, contingency & assumptions in spreadsheet | 0.5 | PM | T07 | - |  |
|  |  | T10 | PLAN | Review risk register, communication plan, quality & acceptance criteria | 1 | PM | T07 | **Yes** |  |
|  |  | T11 | PLAN | Freeze baseline v1.0 and send it to lecturer | 0.5 | PM | T08,T09,T10 | **Yes** | **M1** |
|  |  | T12 | EXEC | Design: data model (ERD) + marking-engine rules | 2 | Dev | T06 | - |  |
|  |  | T13 | EXEC | Wireframes for lecturer & student screens | 1 | BA | T06 | - |  |
| 3 | Sat 14 Nov | T14 | EXEC | Flask skeleton, DB models & synthetic seed data | 3 | Dev | T11,T12 | **Yes** |  |
|  |  | T15 | EXEC | Login & role-based access (lecturer / student) | 2.5 | Dev | T14 | - |  |
|  |  | T16 | EXEC | Course content module: topics covered per week | 2 | Dev | T14 | **Yes** |  |
| 4 | Mon 16 Nov | T17 | EXEC | Question bank tagged by topic (MCQ, true/false, exact text, numeric) | 2.5 | Dev | T16 | **Yes** |  |
|  |  | T18 | EXEC | Assessment builder: test / assignment / exam from topics | 3 | Dev | T17 | **Yes** |  |
|  |  | T19 | CLOSE | Report: draft sections (a)-(d) from PLAN.md | 2 | PM | T11 | - |  |
| 5 | Tue 17 Nov | T20 | EXEC | Student flow: view, answer & submit before deadline | 3 | Dev | T15,T18 | - | **M2** |
|  |  | T21 | EXEC | Marking guide entry (one per assessment, validated) | 2 | Dev | T18 | **Yes** |  |
|  |  | T22 | EXEC | Auto-marking engine for objective types + unit tests | 3 | Dev | T21 | **Yes** |  |
| 6 | Wed 18 Nov | T23 | EXEC | Results: per-student breakdown, lecturer override, CSV export | 2.5 | Dev | T22,T20 | **Yes** | **M3** |
|  |  | T24 | EXEC | Simple results dashboard (per-question & per-topic averages) | 2 | Dev | T23 | - |  |
|  |  | T25 | EXEC | Marking accuracy test: 30 hand-marked synthetic submissions | 2.5 | QA | T23 | **Yes** |  |
| 7 | Thu 19 Nov | T26 | M&C | Progress update #1: actual vs baseline schedule & budget; send to lecturer | 1.5 | PM | - | - | **M4** |
|  |  | T27 | EXEC | Fix defects found by accuracy test; re-run it | 2 | Dev / QA | T25 | **Yes** |  |
|  |  | T28 | EXEC | Optional: short-answer keyword marking (only if SPI >= 1) | 2.5 | Dev | T22 | - |  |
|  |  | T29 | CLOSE | Report: draft section (e) so far (execution, issue log) | 1.5 | PM | T26 | - |  |
| 8 | Fri 20 Nov | T30 | CHANGE | Change review: log any real change requests; impact analysis for each | 2 | PM | T26 | - |  |
|  |  | T31 | CHANGE | Change decision with lecturer; record it; issue baseline v1.1 if approved | 1 | PM; Lecturer decides | T30 | - | **M5** |
|  |  | T32 | EXEC | Hardening: input validation, deadlines, access-control tests | 2 | Dev / QA | T27 | **Yes** |  |
|  |  | T33 | EXEC | UI polish & accessibility pass | 2 | Dev | T23 | - |  |
| 9 | Sat 21 Nov | T34 | CHANGE | Change window 1: build approved change (else reserve; see PLAN 10.4) *(reserve)* | 3 | Dev | T31 | - |  |
|  |  | T35 | CHANGE | Change window 2: verify change + regression (else reserve) *(reserve)* | 3 | QA | T34 | - |  |
| 10 | Mon 23 Nov | T36 | EXEC | System test: full pass, issue log, fix critical defects | 3 | QA / Dev | T32,T35 | **Yes** |  |
|  |  | T37 | CHANGE | If no real change occurred: labelled HYPOTHETICAL change analysis | 2 | PM | T31 | - |  |
|  |  | T38 | EXEC | User guide (lecturer & student) + README | 2 | BA / Dev | T36 | **Yes** |  |
| 11 | Tue 24 Nov | T39 | M&C | Progress update #2: actual vs baseline schedule & budget; send to lecturer | 1.5 | PM | T36 | - | **M6** |
|  |  | T40 | EXEC | Prepare UAT script, test accounts & printed sheets; confirm testers | 1.5 | QA | T38 | **Yes** |  |
|  |  | T41 | EXEC | Final fixes & regression; tag release candidate | 2 | Dev / QA | T36 | - |  |
|  |  | T42 | CLOSE | Report: draft sections (e) complete + (f) skeleton | 2 | PM | T39 | - |  |
| 12 | Wed 25 Nov | T43 | EXEC | UAT with lecturer + 2-3 classmates; record results | 2 | QA; Lecturer + testers | T40,T41 | **Yes** |  |
|  |  | T44 | EXEC | Fix UAT defects; final regression; tag v1.0 | 2.5 | Dev / QA | T43 | **Yes** |  |
|  |  | T45 | CLOSE | Record stakeholder acceptance decision + prepare repository handover record | 1 | PM; lecturer acceptance recorded | T44 | **Yes** | **M7** |
|  |  | T46 | CLOSE | Planned vs actual expenditure; payments/purchases/agreements statement | 1 | PM | T45 | **Yes** |  |
| 13 | Thu 26 Nov | T47 | CLOSE | Lessons-learned register | 1 | PM | T45 | - |  |
|  |  | T48 | CLOSE | Archive index + evidence folder check (dated, no personal data) | 1 | PM | T46 | **Yes** |  |
|  |  | T49 | CLOSE | Assemble final report (10-15 pages) + appendices | 4 | PM | T47,T48,T42 | **Yes** |  |
| 14 | Fri 27 Nov | T50 | CLOSE | Proofread; export report PDF; export schedule & budget files | 2 | PM | T49 | **Yes** |  |
|  |  | T51 | CLOSE | Defence prep (g): key decisions + responses to delay, cost, scope change | 2 | PM | T49 | - |  |
|  |  | T52 | CLOSE | Submit report, schedule/budget files & evidence folder; transfer repository access to lecturer; close logs | 1 | PM | T50 | **Yes** | **M8** |

### 4.1 Critical path
T01 → T03 → T04 → T06 → T07 → T08 / T10 → T11 → T14 → T16 → T17 → T18 → T21 → T22 → T23 → T25 → T27 → T32 → T36 → T38 → T40 → T43 → T44 → T45 → T46 → T48 → T49 → T50 → T52

**Float** (can slip about a day without moving 27 Nov): T02, T05, T13, T19, T24, T28, T29, T33, T37, T42.
**Baseline v1.1 (CR-02, D-19):** the CP column now matches the computed float in `docs/network/cpm-table.md` (critical path 53 h). T10 joins the critical path in parallel with T08 (both feed T11 with zero float). These have float and lost their CP flag: T09 (0.5 h), T12 (0.5 h), T15 (7 h), T20 (2 h), T26, T30 and T31 (21.5 h each), T39 (7.5 h), T41 (1.5 h), T47 (1 h) and T51 (1 h). Progress updates T26 and T39 keep their milestone dates (M4, M6) because they are communication commitments, not because of float.
T34/T35 are the **change window**: management reserve held for an approved change. If no change is approved,
they absorb slippage or are released.

### 4.2 Effort summary
| Item | Hours |
|---|---|
| Work packages (excl. reserve) | 90.5 |
| Recurring control tasks (28 × 0.25 h) | 7 |
| Effort baseline v1.0 (BAC) | 97.5 |
| Approved changes CR-02 to CR-05 (T53–T56, v1.1) | 8 |
| **Effort baseline v1.1 (BAC)** | **105.5** |
| Management reserve: change window T34–T35 (committed to the recovery plan, D-13) | 6 |
| Total scheduled | 111.5 |

### 4.3 Recovery plan and working calendar (D-13, D-14; 14 Nov 2026)
**Working calendar.** No project work is done on Sundays (15 and 22 Nov; D-14). The baseline above uses 14 working days,
Mon–Sat, Thu 12 Nov – Fri 27 Nov; the end date depends on the lecturer's decision on CR-01.

**Recovery from the lost day.** No project work was done on Fri 13 Nov (issue I-02; SPI ≈ 0.37 at end of 13 Nov). The
student **keeps the baseline unchanged** and measures the slip as variance in EVM and in progress update #1. The working
plan below recovers the day by using the 6 h change reserve (T34–T35) and dropping optional T28. End date and cost baseline
do not change. Live copy: `script-d_Schedule.xlsx → Schedule`, columns R–S; the planner holds the same dates.

| Date | Baseline work | Recovery plan |
|---|---|---|
| Sat 14 Nov | T14–T16 | T06, T07 (done), T08–T11 (baseline freeze), T12, T13 |
| Sun 15 Nov | (not worked) | (not worked) |
| Mon 16 Nov | T17–T19 | T14, T15, T16 |
| Tue 17 Nov | T20–T22 | T17, T18 |
| Wed 18 Nov | T23–T25 | T20, T21, T22 (M2: baseline 17 Nov → forecast 18 Nov) |
| Thu 19 Nov | T26–T29 | T26 progress update #1 (date kept), T23 (M3: 18 → 19 Nov), T25, T29 |
| Fri 20 Nov | T30–T33 | T27, T30, T24 |
| Sat 21 Nov | T34–T35 (reserve) | T31 (M5: 20 → 21 Nov), T32, T33, T19 |
| Sun 22 Nov | (not worked) | (not worked) |
| Mon 23 Nov → | as baseline | as baseline |

**Consequences:** the change reserve (6 h) is fully used, so a real change raised after this date is handled by
trading off Should items (T24, T33) or analyses it as hypothetical (T37). **T28** is dropped (optional keyword marking).
M2, M3 and M5 slip one day each; M4 and M6–M8 keep their dates.

**Fallback if CR-01 is rejected (finish by Wed 25 Nov).** The work planned for 23–27 Nov must fit into 23–25 Nov:
about 73.5 h of tasks from Mon 16 Nov over 9 working days (~8.7 h/day). Full scope is retained and T24 (dashboard) and T33
(UI polish) first, through the change log, if SPI < 0.9 at progress update #1. the schedule is then re-issued
as baseline v1.1.

### 4.4 Baseline v1.1 additions (T31, Sat 21 Nov 2026; D-19)
The lecturer's reply of 20 Nov 08:32 approved CR-02 to CR-05 (D-19). The approved work is added as four tasks. Their hours were never in the v1.0 BAC, so the BAC rises by 8 h; the 6 h reserve stays with the recovery plan (D-13), and issue I-04 records that no reserve funds these changes.

| Day | Date | ID | Phase | Task | Est (h) | Owner | Depends on | CP | Milestone |
|---|---|---|---|---|---|---|---|---|---|
| 4 | Mon 16 Nov | T53 | CHANGE | CR-02: network diagram and CPM table (built 16 Nov, before the decision) | 0.5 | PM | T11 | - |  |
| 5 | Tue 17 Nov | T54 | CHANGE | CR-03: course units, lecturer–unit and student–unit links (built 17 Nov, before the decision) | 3 | Dev | T18 | - |  |
| 9 | Sat 21 Nov | T55 | CHANGE | CR-04: lecturers add and join course units (in change window T34) | 1.5 | Dev | T31, T54 | - |  |
|  |  | T56 | CHANGE | CR-05: sign-in / sign-up landing page; registration number decides the role, checked against a pre-loaded list (T34–T35) | 3 | Dev | T55 | - |  |

T55 and T56 have float: they must finish before the system test (T36, Mon 23 Nov), which regression-tests them. Verification (process step 5) is part of each estimate and is repeated in T36.

---

## 5. Milestones
| ID | Milestone | Date (baseline) | Exit criteria | Actual / forecast |
|---|---|---|---|---|
| M0 | Charter & scope approved | Thu 12 Nov | Lecturer's approval recorded; feedback applied | **Actual Fri 13 Nov** (I-01) |
| M1 | Baseline v1.0 frozen | Fri 13 Nov | WBS, schedule, budget, risks, comms, quality complete; sent to lecturer | **Actual Sat 14 Nov**, sent 19:16 (I-02) |
| M2 | Online assessment flow works | Tue 17 Nov | Lecturer builds an assessment; student submits before deadline | Forecast Wed 18 Nov (D-13) |
| M3 | Auto-marking end to end | Wed 18 Nov | Guide → automatic marks → results, override, CSV | Forecast Thu 19 Nov (D-13) |
| M4 | Progress update #1 sent | Thu 19 Nov | Actual vs baseline schedule & budget, EVM, issues, risks | **Actual Thu 19 Nov**, sent 14:40 |
| M5 | Change decision recorded | Fri 20 Nov | Each real change request has impact analysis and a lecturer decision, **or** "no change requested" recorded | **Actual Sat 21 Nov** (D-13, D-19): CR-02 to CR-05 approved; baseline v1.1 issued |
| M6 | Progress update #2 sent | Tue 24 Nov | As M4, plus system-test result | Forecast Tue 24 Nov |
| M7 | UAT and deliverable acceptance | Wed 25 Nov | UAT outcomes recorded; lecturer acceptance recorded; handover plan documented | **Actual Fri 27 Nov:** lecturer verbally accepted the deliverables during UAT (project manager's confirmation); returned sheet has no written signature. Scenario outcomes remain incomplete. Repository handover is scheduled for submission, not yet completed |
| M8 | Project closed & submitted | Fri 27 Nov | Report PDF, spreadsheets, evidence folder submitted; logs closed; repository handover completed | **Pending submission.** Planned 27 Nov; official submission deadline Wed 2 Dec 2026 |

---

## 6. Resource plan
**Individual project.** One person holds four named roles so responsibilities stay traceable. Hours are logged against the
role held at the time.

| Role | Held by | Responsibilities | Planned hours | % of 97.5 h |
|---|---|---|---|---|
| Project manager (accountable) | Student | Charter, planning, control, changes, communication, closing, report, defence | 43 | 44% |
| Business analyst | Student | Requirements, wireframes, user guide | 5 | 5% |
| Developer | Student | Design, build, defect fixing | 40.5 | 42% |
| Tester / QA | Student | Accuracy test, system test, UAT, regression | 9 | 9% |
| **Total** | | | **97.5** | 100% |

| Others | Contribution | Time |
|---|---|---|
| Course lecturer | Approvals, change decision, UAT, acceptance | ~2 h of their time |
| 2–3 classmates (testers) | UAT as students on 25 Nov | ~30 min each |

**Equipment:** one laptop, browser, access to a printer (12 pages planned).

---

## 7. Risk register

Probability (P) and Impact (I): 1 = very low … 5 = very high. **Score = P × I. Priority: High ≥ 15, Medium 8–14, Low ≤ 7.**
The register is reviewed at the start of every working day and formally in each progress update.

| ID | Risk (cause → event → effect) | P | I | Score | Priority | Response (strategy: action) | Trigger | Owner |
|---|---|---|---|---|---|---|---|---|
| R01 | Answer variations → engine mis-marks → wrong results, O3 fails | 4 | 5 | 20 | **High** | **Mitigate**: objective types only in Must scope; normalise case/spaces; numeric tolerance; 30-submission accuracy test; lecturer override | Any mismatch in accuracy test | QA |
| R02 | 14 working days, one person → tasks overrun → milestones slip | 3 | 4 | 12 | Medium | **Mitigate**: critical path first; daily EVM; 6 h reserve; drop Could, then Should items first | SPI < 0.9 | Project manager |
| R03 | Report & evidence underestimated → weak PM marks | 1 | 5 | 5 | Low | **Mitigate**: draft report sections as work happens (T19, T29, T42); evidence saved daily | Report < 50% drafted by 24 Nov | Project manager |
| R04 | Lecturer requests a scope change mid-project (e.g. paper tests) → extra work | 5 | 4 | 20 | **High** | **Accept (active)**: change control; 6 h + UGX 6,000 reserve; trade off Could/Should items | Change request received | Project manager; lecturer decides |
| R05 | Lecturer unavailable for approval/UAT → milestones blocked | 3 | 4 | 12 | Medium | **Mitigate**: book slots now; accept email or WhatsApp approval (lecturer replies there); UAT by screen-share if needed | No reply 24 h before a milestone | Project manager |
| R06 | Illness or other coursework → lost days | 4 | 4 | 16 | **High** | **Mitigate**: reserve; afternoons daily; **escalate** to lecturer if > 1 day lost | > 4 h lost in a day | Project manager |
| R07 | Student can see guide or others' answers, or claims a role at sign-up (CR-05) → integrity breach | 3 | 2 | 6 | Low | **Avoid**: role checks on every route; access-control tests (T32); from 18 Nov the Dev gets each day's task guide at the start of the day and works through it personally, to learn how the access checks work inside | Any access test fails | Developer |
| R08 | Laptop failure, no backup → work lost | 2 | 5 | 10 | Medium | **Mitigate**: push to private remote daily; evidence folder synced | No push in 24 h | Developer |
| R09 | Scope creep / gold-plating → delay | 3 | 3 | 9 | Medium | **Avoid**: out-of-scope list; every new idea goes to the change log | Work started without a log entry | Project manager |
| R10 | Personal data appears in evidence or test data → confidentiality breach | 2 | 4 | 8 | Medium | **Avoid**: synthetic data; testers named by role; redact screenshots | Real names/IDs found in check (T48) | Project manager |
| R11 | Too few UAT testers → weak validation | 1 | 2 | 2 | Low | **Mitigate**: invite 3 by 21 Nov; lecturer counts as tester | < 2 confirmed by 23 Nov | QA |
| R12 | Printing price or printer access differs from plan | 2 | 1 | 2 | Low | **Accept**: 15% contingency; print only what needs signing | Price > 500 UGX/page | Project manager |
| R13 | Lecturer does not accept 14 working days ending 27 Nov (CR-01) → period must end 25 Nov → 2 working days lost, ~8.7 h/day needed | 1 | 4 | 4 | Low | **Mitigate**: ask for a written decision in the baseline email (14 Nov); fallback plan ready (section 4.3: finish by 25 Nov, cut T24/T33 first if SPI < 0.9) | CR-01 rejected, or no reply by Tue 17 Nov | Project manager |

**Risk-review log**

| Date | Risk | Change | New score | Action |
|---|---|---|---|---|
| 11 Nov | All | Initial identification | - | Register drafted |
| 12 Nov | R05 | **Triggered**: lecturer not on campus on approval day → issue I-01 | 12 (P 3→5 for today, I 4) | Approval to be requested by email (charter emailed Fri 13 Nov 02:10) |
| 12 Nov | R11 | Testers confirmed (names held privately; Tester A/B/C in records) | 6 → 2 (P 3→1, I 2) | Trigger "fewer than 2 confirmed" no longer applies |
| 14 Nov | R05 | Occurrence resolved: lecturer gave go-ahead by WhatsApp 13 Nov 04:22 (I-01 closed). Shows he answers remotely | 12 (P back to 3, I 4) | WhatsApp added as a channel; agree change-decision (20 Nov) and UAT (25 Nov) slots in baseline email (T11) |
| 14 Nov | R02 | **Triggered**: no project work on 13 Nov; SPI ≈ 0.37 at end of 13 Nov (PV 15.5 h, EV 5.75 h), below the 0.80 threshold | 16 → 20 (P 4→5) | Issue I-02; replan in T08 using the reserve; report to lecturer in baseline email |
| 14 Nov | R06 | **Triggered**: one full day lost to other commitments (13 Nov), at the "> 1 day → escalate" limit | 12 → 16 (P 3→4) | Covered by I-02; lecturer informed in baseline email |
| 14 Nov | R08 | **Triggered**: no push since 12 Nov 11:30 | 10 (unchanged) | Committed and pushed 14 Nov |
| 14 Nov | R13 | **New**: working calendar changed to Mon–Sat (D-14); end date 27 Nov depends on lecturer approving CR-01 | 12 (P 3, I 4) | Decision requested in baseline email; fallback plan in section 4.3 |
| 16 Nov | R02 | Still triggered, recovering: recovery-plan day 1 done in full (T14, T15, T16); SPI 0.68 → 0.76 (PV 31.5 h, EV 24 h), still below 0.80. The lecturer already knows about the slip (baseline email, 14 Nov) | 20 (unchanged) | Keep to the recovery plan; back on baseline dates by 23 Nov (I-02) |
| 16 Nov | R06 | No day lost; 3.5 h worked, and every planned task done | 16 (unchanged) | None |
| 16 Nov | R07 | Response in place early: sign-in and role checks guard every route (T15), with tests that walk every page. Ownership checks (US-02 AC2) and hiding guides (AC3) come with T20 and T23 | 10 (unchanged) | Keep P 2 until those checks pass |
| 16 Nov | R08 | **Triggered**: no push since 14 Nov 20:53; 4 commits local only | 10 (unchanged) | Pushed 16 Nov |
| 16 Nov | R09 | **Triggered**: network diagram built without a log entry first | 9 (unchanged) | Logged the same day as CR-02 for the lecturer's decision; nothing more built for it |
| 16 Nov | R13 | No reply to CR-01 yet; trigger date is Tue 17 Nov | 12 (unchanged) | Follow up with the lecturer on 17 Nov; fallback plan (section 4.3) ready |
| 17 Nov | R02 | Still triggered: recovery-plan day 2 done (T17, T18); SPI 0.76 → 0.74 (PV 40 h, EV 29.5 h), below 0.80 and the 0.9 trigger | 20 (unchanged) | Keep to the recovery plan; T20–T22 on 18 Nov (M2 forecast) |
| 17 Nov | R06 | **Triggered**: more than 4 h lost to other coursework (2 h worked against 8.5 h planned); the work itself is going faster than planned (CPI 2.19) | 16 (unchanged) | Watch the load on 18 Nov; the lecturer already knows about the slip |
| 17 Nov | R13 | **Occurrence resolved**: the PM reads the lecturer's email of 16 Nov 08:10 as approving CR-01 (D-16) and counts it confirmed; the trigger "no reply by 17 Nov" no longer applies | 12 → 4 (P 3→1, I 4) | CR-01 approved; v1.0 stands; fallback plan not needed. Confirm in progress update #1 (19 Nov) |
| 17 Nov | R09 | **Triggered again**: course units (CR-03) built before the lecturer's decision; CR-04 and CR-05 were logged without building | 9 (unchanged) | CR-03 to CR-05 logged on the day; raise them in progress update #1 |
| 17 Nov | R08 | Cleared: pushed 17 Nov | 10 (unchanged) | None |
| 17 Nov | R03 | Report not started (T19 was planned for 16 Nov) | 15 (unchanged) | Start drafting on 18 Nov (1 h, added to the planner); T19 recovery date stays 21 Nov |
| 17 Nov | R05, R07 | No change. R05: he answers by email. R07: scoping by course unit is tested; ownership checks come with T20 and T23 | 12 and 10 (unchanged) | Keep R07 at P 2 until those checks pass |
| 18 Nov | R02 | PM's review: probability set to 1 and priority to Low. T20, T21 and T22 were all done on their recovery date (M2). SPI 0.74 → 0.79 (PV 47.5 h, EV 37.5 h), still below the 0.9 trigger, so the response stays active | 20 → 4 (P 5→1) | Keep the recovery plan; back on baseline dates by 23 Nov (I-02) |
| 18 Nov | R06 | PM's review: probability lowered. No day lost; 5.17 h worked and the day's three tasks done | 16 → 12 (P 4→3) | Keep the reserve and weekend capacity; escalation rule stays |
| 18 Nov | R11 | PM's review: the three testers are confirmed (12 Nov), so the register now shows the 12 Nov change | 6 → 2 (P 3→1) | None |
| 18 Nov | R07 | Ownership checks (T20) and guide confidentiality (T21) are built and tested. New response: the Dev gets each day's task guide at the start of the day and works through it, to learn the inner workings of the access checks | 10 (unchanged) | Keep P 2 until the access-control tests (T23, T32) pass |
| 19 Nov | R02 | Probability raised: the 18 Nov rescore to P 1 is reversed. SPI 0.79 at the close of 18 Nov (PV 47.5 h, EV 37.5 h) is still below the 0.9 trigger and the 0.80 escalation line, and the Progress sheet reads RED. T19 (report) is not started. If all four of today's tasks are finished, SPI would be about 0.82, still under 0.9 | 4 → 12 (P 1→3) | Recovering in progress update #1 today (escalation to the lecturer); keep the recovery plan; back on baseline dates by Mon 23 Nov (I-02); rescore at tonight's close with the day's actuals |
| 20 Nov | R06 | Probability raised: theory exams start Monday and more time needs to be dedicated to preparation for them | 12 → 16 (P 3→4) | Putting most work in the afternoon, to leave the mornings and nights to exam work. |
| 20 Nov | R03 | Probability lowered: all information is being recorded as it happens, so the probability of wrong information being recorded is going down | 15 → 5 (P 3→1) | Making sure to continue prompt reporting of information as soon as it happens in all the necessary files and positions. |
| 21 Nov | R04 | **Occurred**: CR-02 to CR-05 approved (PM's reading of the lecturer's reply of 20 Nov 08:32 to progress update #1, D-19). CR-04 and CR-05 are not built yet: est. 4.5 h of new work, and the 6 h reserve is already committed to the recovery plan (D-13) | 12 → 20 (P 3→5) | Issue I-04; build CR-04 and CR-05 in today's change windows (T34–T35) on top of T32 and T33; issue baseline v1.1 with the extra hours (BAC rises) |
| 21 Nov | R07 | Probability raised: CR-05 adds self-registration, so anyone could try to claim a role at sign-up | 4 → 6 (P 2→3) | CR-05 option (c): only registration numbers on a pre-loaded list can sign up; the number's format decides the role; T32 access-control tests cover sign-up and the unit forms |
| 21 Nov | R02 | Still triggered: SPI 0.86 at the close of 20 Nov, below the 0.9 trigger; today's load grows by 4.5 h (CR-04, CR-05) | 12 (unchanged) | Work into the evening; T19 and T33 have float and go last |
| 21 Nov | R06 | No change: theory exams start Mon 23 Nov | 16 (unchanged) | As 20 Nov |
| 21 Nov | R09 | No change. CR-02 and CR-03 were built before the decision; the lecturer has now approved them, so neither has to be reverted | 9 (unchanged) | CR-04 and CR-05 are built only after the approval (step 3 kept) |
| 21 Nov | R02 | Trigger cleared at the day's close: SPI 0.97 (PV 71.5 h, EV 69 h, baseline v1.1), above 0.9 for the first time since 13 Nov | 12 (unchanged) | Keep the critical path first on 23 Nov (T36); close I-02 if T36 starts on its baseline date |
| 23 Nov | R06 | **Triggered**: theory exams. The SPM paper (09:00–12:00) and the AI Model Deployment paper (Tue 24 Nov, 14:00) take most of the day; project work is limited to T36 (core pass), T38 and the logs | 16 (unchanged) | Keep the Mon–Sat calendar; T36 and T38 done in the late evening, tomorrow's tasks re-planned on 24 Nov |
| 23 Nov | R08 | **Triggered**: no push since Fri 20 Nov 00:36 (14 local commits) | 10 (unchanged) | Pushed 23 Nov, 08:10 |
| 23 Nov | R02 | No change at the start of the day: SPI 0.97 at the close of 21 Nov. T36 (critical path) is moved from 09:00 to 00:10 because of the exam; re-check after today's status log | 12 (unchanged) | I-02 stays open: T36 did not start on its baseline date |
| 24 Nov | R11 | Trigger check: testers confirmed = N (needed 2 by 23 Nov) | 2 (unchanged) or raised | Fallback: lecturer is a tester; UAT by screen-share if needed |
| 27 Nov | R02 | **Interim trigger, recovered by close:** the 13:49 EAT snapshot showed SPI 0.87 (PV 105.5 h, EV 91.8 h), below the 0.90 trigger. The saved close-of-day Progress sheet later recorded SPI 0.93 (EV 98.0 h, AC 67.7453 h), above the trigger. The interim amber signal is retained as a time-specific reading; the final signal is GREEN. One task remained late. | 12 (unchanged) | The same-day review and closure work improved SPI above the 0.90 threshold by close. Continue protecting T50–T52, monitor the one remaining late task and reassess at final submission. |

---

## 8. Quality plan & acceptance criteria

### 8.1 Definition of done
- [ ] Acceptance criteria met and demonstrated
- [ ] Code committed and pushed; tests green
- [ ] No access-control leak (guide and others' answers hidden from students)
- [ ] Inputs validated with clear errors 

   
- [ ] Docs updated; task ticked in planner; hours logged; evidence saved

### 8.2 Measurable acceptance criteria
| Deliverable | Criterion | Target | Measured in |
|---|---|---|---|
| Marking engine | Agreement with hand-marking, objective items (30 submissions × 10 items) | **100%** | T25/T27 |
| Marking engine | Same input marked twice gives same result | 100% | T25 |
| Marking engine | Re-mark after guide correction updates all affected submissions | 100% | T36 |
| Submission | Submissions stored with timestamp; late ones blocked | 100% of UAT cases | T43 |
| Access control | Student cannot open guide, others' results or lecturer pages | 0 failures | T32 |
| Release | Open critical / high defects | 0 / 0 | T44 |
| UAT | Scripted scenarios passed | ≥ 90% first run, 100% after fixes | T43–T44 |
| Usability | Testers finish "take and submit a test" without help | ≥ 2 of 3 testers | T43 |
| Report | Length and coverage | 10–15 pages; sections (a)–(g) all present | T49–T50 |
| Requirements coverage | Every Must user story (US-01 – US-12, `docs/requirements.md`) has its acceptance criteria passed | 100% | T43 |
| Schedule | Delivered by | 27 Nov | M8 |

### 8.3 Testing approach
Unit tests (pytest) for each marking rule; integration tests via Flask test client for create → submit → mark →
results; access-control tests; a 30-submission accuracy test hand-marked **before** running the engine; full
regression after every change; scripted UAT with sign-off. Defects are logged in the issue log (Critical/High/Medium/Low).

---

## 9. Communication plan
| What | To | Purpose | When | Channel | Owner |
|---|---|---|---|---|---|
| Charter & scope approval | Lecturer | Approve a feasible scope (exam requirement) | Thu 12 Nov (planned); **actual:** charter emailed Fri 13 Nov 02:10, WhatsApp go-ahead 04:22 (I-01, D-12) | In person + printed charter; confirm by email (actual: email + WhatsApp) | Student |
| Baseline v1.0 | Lecturer | Inform: what will be delivered, when, and the budget; report the 13 Nov slip and recovery plan | Sat 14 Nov (was Fri 13 Nov; I-02) | Email with spreadsheets attached | Student |
| Progress update #1 | Lecturer | Actual vs baseline schedule & budget, risks, issues | Thu 19 Nov | Email (template section 11.3) | Student |
| Change request & decision | Lecturer | Decide on any real change | When raised; review Fri 20 Nov, decision Sat 21 Nov (D-13) | Email or meeting; recorded in change log | Student |
| UAT invitation | Testers, lecturer | Book a slot; share script | By Sat 21 Nov | Message / email | Student |
| Progress update #2 | Lecturer | As #1, plus test results | Tue 24 Nov | Email | Student |
| UAT and acceptance | Lecturer | Evaluate UAT and decide whether to accept deliverables | Wed 25 Nov (actual acceptance 27 Nov) | UAT; verbal acceptance recorded with evidence limitation | Student |
| Repository handover | Lecturer | Receive repository access | At final submission (T52) | GitHub access/ownership transfer; record actual method and acknowledgement | Student |
| Escalation | Lecturer, then HoD | Blocked milestone or major risk | Within 24 h of trigger | Email / in person | Student |
| Daily status | Self (record) | Control | Daily | Status log + spreadsheet | Student |
| Final submission | Examiner | Submit report, editable workbooks and evidence | Planned Fri 27 Nov; official deadline Wed 2 Dec | Exam submission channel | Student |

Every email or message sent or received is saved (PDF or screenshot) in that day's evidence folder.

**WhatsApp** is a working channel with the lecturer (he replied there on 13 Nov). Anything agreed on WhatsApp is confirmed by email the same day and saved as a screenshot with phone numbers hidden (R10).

---

## 10. Change management

### 10.1 Process
1. **Raise**: any stakeholder raises a change; it is logged **the same day** with the real date and source.
2. **Analyse**: impact on scope, schedule, cost (hours and UGX), risk and quality; options; recommendation.
3. **Decide**: the lecturer (sponsor) approves, rejects or defers. The decision and its evidence are filed.
4. **Replan**: if approved, baseline v1.1 is issued (schedule and budget spreadsheets, WBS, risks) and funds it from the reserve (6 h + UGX 6,000), then by dropping Could/Should items.
5. **Implement & verify**: in the change window (T34–T35), with full regression.
6. **Communicate & close**: affected stakeholders are informed and the log entry is closed with evidence.

No change is implemented before step 3. A change requested **before** the baseline (for example at the
approval meeting on 12 Nov) is part of the initial scope, not a change request.

### 10.2 Change log
| CR ID | Date raised | Raised by | Description | Impact (scope / schedule / cost / risk / quality) | Decision | Decided by / date | Baseline | Implemented | Verified | Closed |
|---|---|---|---|---|---|---|---|---|---|---|
| CR-01 | 14 Nov | Project manager | Mon–Sat working calendar (Sabbath); end date 25 → 27 Nov (14 working days), before the 2 Dec submission deadline | Scope none; schedule +2 calendar days; cost 0 h / UGX 0; risk R13; quality none | **Approved** (PM's reading of the lecturer's email of 16 Nov 08:10, D-16; to be confirmed 19 Nov) | Lecturer, 16 Nov | v1.0 stands; no v1.1 | | | |
| CR-02 | 16 Nov | Project manager | Network diagram (activity on node, CPM values) of the baseline for the report; built before it was logged (R09) | Scope: one PM artefact, product none; schedule none; cost 0.5 h / UGX 0; risk R09; quality: CPM check, 12 CP flags in section 4 differ from computed float | **Approved**: option (a) use it in the report; CP column corrected (PM's reading of his reply to progress update #1, D-19) | Lecturer, 20 Nov 08:32 | v1.1 (T53) | 16 Nov | 21 Nov | 21 Nov |
| CR-03 | 17 Nov | Project manager | Course units: lecturer picks the unit they set for; many-to-many lecturers and units; student dashboard by unit, with the lecturer's name on each assessment; built before it was logged (R09) | Scope: new unit entity and screens (reverses A-04, DM-2); schedule none; cost est. 3 h / UGX 0 (outside BAC); risk R09; quality: tests rewritten | **Approved**: option (a) keep it (PM's reading of his reply to progress update #1, D-19) | Lecturer, 20 Nov 08:32 | v1.1 (T54) | 17 Nov | 21 Nov | 21 Nov |
| CR-04 | 17 Nov | Project manager | Lecturers add a course unit and join an existing one (completes CR-03) | Scope: two forms and checks; schedule none yet; cost est. 1.5 h / UGX 0 (outside BAC); risk: joining needs no approval; quality: tests | **Approved**: option (a) add and join (PM's reading of his reply to progress update #1, D-19) | Lecturer, 20 Nov 08:32 | v1.1 (T55) | 21 Nov | 21 Nov | 21 Nov |
| CR-05 | 17 Nov | Project manager | Sign in / sign up landing page; the registration number decides student or lecturer (reverses A-01, changes US-01) | Scope: sign-up flow and role rule; schedule none yet; cost est. 3 h / UGX 0 (outside BAC); risk: access control (R07), role claimed at sign-up; quality: tests | **Approved**: option (c) pre-loaded list of registration numbers (PM's reading of his reply to progress update #1, D-19) | Lecturer, 20 Nov 08:32 | v1.1 (T56) | 21 Nov | 21 Nov | 21 Nov |
| | | | | | | | | | | |

### 10.3 Known candidate: paper-based assessments (risk R04)
During planning, the possibility was identified that lecturers may want to use script'd with **hard-copy tests**. They are
**not** in scope. They are logged as a change only if a stakeholder requests them after the baseline; the
pre-assessment below then starts the impact analysis:

| Option | Content | Extra effort | Note |
|---|---|---|---|
| A | Reject | 0 | Online only |
| B | Printable test & answer sheet; lecturer types each script's answers into a capture form; marked by the existing engine; results labelled online/paper | ~10 h, UGX ~6,000 printing for a trial | Fits: 6 h reserve + T28 (2.5 h) + T37 (2 h, not needed if a real change occurs) |
| C | B + OCR scanning of handwriting | 40–60 h | Not feasible in 14 working days |

### 10.4 If no real change occurs (decided on Mon 23 Nov, T37)
*Not needed: real changes CR-02 to CR-05 were approved (D-19, 21 Nov), so T37 is released.*

A change analysis is written with the heading **"HYPOTHETICAL CHANGE: this did not happen"**, using section 10.3 option B as the scenario.
It shows the full process steps 1–6 as *what would be done*, with impact numbers, but no fake dates, approvals or
signatures. The reserve hours are then either used (T34–T35) for slippage or releases them, and the progress update says
which.

---

## 11. Monitoring and control

### 11.1 Method
Earned value in **effort hours**, plus cash tracking in UGX. Live values are computed in `script-d_Schedule.xlsx →
Progress` from the yellow cells completed each evening.

- **BAC** = 97.5 h. **PV** = planned hours up to the status date. **EV** = Σ(planned hours × % complete). **AC** = actual hours.
- SV = EV − PV, **SPI** = EV / PV, CV = EV − AC, **CPI** = EV / AC, EAC = BAC / CPI, VAC = BAC − EAC.
- **Cash:** planned spend to date vs actual (`script-d_Budget.xlsx`).
- **Thresholds:** SPI or CPI < 0.90 → corrective action the same day; < 0.80 → tell the lecturer.

### 11.2 Planned value curve (baseline v1.0, reserve excluded)
| Day | Date | PV that day (h) | Cumulative PV (h) | % of BAC |
|---|---|---|---|---|
| 1 | Thu 12 Nov | 8 | 8 | 8% |
| 2 | Fri 13 Nov | 7.5 | 15.5 | 16% |
| 3 | Sat 14 Nov | 8 | 23.5 | 24% |
| 4 | Mon 16 Nov | 8 | 31.5 | 32% |
| 5 | Tue 17 Nov | 8.5 | 40 | 41% |
| 6 | Wed 18 Nov | 7.5 | 47.5 | 49% |
| 7 | Thu 19 Nov | 8 | 55.5 | 57% |
| 8 | Fri 20 Nov | 7.5 | 63 | 65% |
| 9 | Sat 21 Nov | 0.5 | 63.5 | 65% |
| 10 | Mon 23 Nov | 7.5 | 71 | 73% |
| 11 | Tue 24 Nov | 7.5 | 78.5 | 81% |
| 12 | Wed 25 Nov | 7 | 85.5 | 88% |
| 13 | Thu 26 Nov | 6.5 | 92 | 94% |
| 14 | Fri 27 Nov | 5.5 | 97.5 | 100% |

### 11.3 Progress update template (used on 19 Nov and 24 Nov)
```markdown
# script'd: progress update #<1|2>, status date <date>
Overall: 🟢 On track / 🟡 At risk / 🔴 Off track       To: Course lecturer      From: <student>

1. Summary (3 lines)
2. Schedule vs baseline: PV, EV, SV, SPI; milestones planned vs actual/forecast; late tasks and why
3. Budget vs baseline: effort AC vs EV (CV, CPI, EAC); cash planned to date vs actual (UGX)
4. Work completed / planned next
5. Issues (from issue log) and actions
6. Top risks and changes in score
7. Changes: requested / decided / none
8. Decisions needed from the sponsor
```
Each sent update is saved as a PDF in `evidence/2026-11-19/` and `evidence/2026-11-24/` and pastes the values into the
snapshot table on the Progress sheet.

### 11.4 Logs (created in T02, kept in `docs/`)
| Log | Columns |
|---|---|
| Status log `status-log.md` | Date · tasks done · hours · PV · EV · AC · SPI · CPI · cash spent · blockers · tomorrow |
| Issue log `issue-log.md` | ID · date raised · description · type (defect/blocker/other) · severity · owner · action · due · status · date closed |
| Change log | section 10.2 (copied to `change-log.md`) |
| Decision log `decision-log.md` | Date · decision · options considered · reason · who decided (feeds the defence, section 15) |

### 11.5 Cadence
Daily: risk review (start of day), status + issue log (end of day). Progress updates: 19 and 24 Nov. Change review: 20 Nov
and whenever a change is raised. Milestone exit criteria checked at M0–M8.

---

## 12. Budget, procurement & tooling

### 12.1 Itemised budget (UGX); editable version `deliverables/script-d_Budget.xlsx`
| ID | Item | Qty | Unit cost | Planned | Basis / assumption |
|---|---|---|---|---|---|
| B01 | Printing: charter for lecturer signature | 2 pages | 500 | 1,000 | Signed copy is approval evidence |
| B02 | Printing: UAT scripts & feedback forms | 8 pages | 500 | 4,000 | 4 testers × 2 pages |
| B03 | Printing: acceptance & handover forms | 2 pages | 500 | 1,000 | For signatures |
| B04 | Software & tools | 1 lot | 0 | 0 | Free / open-source |
| B05 | Hosting / domain | - | 0 | 0 | Runs locally |
| B06 | Internet / data | - | 0 | 0 | Student: no data-bundle cost |
| B07 | Transport | - | 0 | 0 | Student: no transport cost |
| B08 | Electricity | - | 0 | 0 | Assumption: no separate bill |
| B09 | Labour (own time, 97.5 h) | - | 0 | 0 | Unpaid; tracked in hours, not cash |
| | **Base estimate** | | | **6,000** | |
| | Contingency (15%) | | | 900 | Reprints, extra pages, price at top of range |
| | **Cost baseline** | | | **6,900** | |
| | Management reserve | | | 6,000 | Released only by an approved change (e.g. 12-page paper-test trial) |
| | **Total project budget** | | | **12,900** | |

Price assumption: the planning estimate used UGX 200–500 per page; the plan uses 500 so actual spend should come in at or under plan.

### 12.2 Procurement and agreements
The plan includes no purchases, contracts, licences or paid agreements. Printing is paid for in cash on the day and the receipt is saved
(or a note if none is given) as evidence. Closing (T46) states the final status of every item.

### 12.3 Tooling
| Need | Choice | Why |
|---|---|---|
| Backend | Python 3.12+ with Flask 3 | Small, fast to build alone; marking logic is natural in Python |
| Database | SQLite via Flask-SQLAlchemy | Zero setup; one file; easy to demo and archive |
| Frontend | Jinja2 templates + a custom paper stylesheet (D-15) | Matches the paper design in the wireframes; fonts stored locally so the app runs offline |
| Auth | Flask-Login + Werkzeug hashing | Standard role checks |
| Tests | pytest + Flask test client | Standard, fast |
| Version control | Git + private remote | Backup (R08) and dated evidence (commit history) |
| Schedule & budget | LibreOffice Calc / Excel (`.xlsx`) | Exam asks for editable spreadsheet files |
| Report | Markdown/Writer → PDF | - |
| Daily tasks | `task` planner | Already in use |
| WBS progress tracking | Trello (free plan) | Visual status per work package (Backlog → This week → In progress → Done) and checklist progress per task; free; updated with the daily status log |

---

## 13. Closing

### 13.1 Closing records (T45–T48)
| Record | Content | Evidence |
|---|---|---|
| Stakeholder acceptance | Deliverables list, acceptance criteria results, lecturer's decision, date and evidence limitations | UAT record and project-manager confirmation of verbal acceptance |
| Repository handover | GitHub repository access/ownership transfer to lecturer at submission; record the actual method, date and acknowledgement after transfer | Handover record, completed at T52 |
| Planned vs actual expenditure | Cash per budget line (planned, actual, variance, reason); effort BAC vs AC by work package; final SPI/CPI | `script-d_Budget.xlsx`, Progress sheet |
| Payments, purchases & agreements | Status of each (expected: printing paid in cash, no purchases, no agreements) | Receipts or a statement |
| Lessons learned | Register below | `docs/lessons-learned.md` |
| Archive index | Every file with path, date, description | `ARCHIVE-INDEX.md` |

### 13.2 Final deliverables checklist
- [ ] Report PDF (10–15 pages + appendices) covering (a)–(g)
- [ ] `script-d_Schedule.xlsx` with actuals filled; `script-d_Budget.xlsx` with actuals filled
- [ ] Evidence folder: one dated folder per working day; no personal data
- [ ] Charter approval, baseline email, 2 progress updates, change log (real or hypothetical), issue log, status log, decision log
- [ ] UAT results, acceptance, handover record, expenditure statement, lessons learned, archive index
- [ ] Source code tagged v1.0, README, user guide

### 13.3 Lessons learned
The narrative lessons-learned record is maintained in `docs/lessons-learned.md` and incorporated into the final report. The lecturer's verbal acceptance during UAT is recorded; handover evidence and the disposition of UAT observations remain separately documented.

Reflection questions: Which estimates were furthest off, and why? Did the risk register predict what happened? Was the reserve needed? How did the change process work (time to decision, accuracy of the impact estimate)? What should have been cut earlier?

### 13.4 Handover record template
| Item | Version / location | Handed to | Method | Date | Received (signature/email) |
|---|---|---|---|---|---|
| Source code | Git tag v1.0 | Lecturer | Repo link or zip | | |
| README & user guide | `docs/` | Lecturer | With source | | |
| Demo data & accounts | seed script | Lecturer | With source | | |
| Known issues & deferred items | Closure section of report | Lecturer | Report | | |

### 13.5 Evidence folder & archive conventions
```
evidence/
├── 2026-11-11/   pre-period planning drafts (disclosed as such)
├── 2026-11-12/   charter approval, meeting notes …
├── …            one folder per working day
└── 2026-11-27/   submission confirmation
```
File names: `YYYY-MM-DD_<type>_<short-description>.<ext>` (e.g. `2026-11-12_approval_charter-signed.pdf`). Types:
approval, email, meeting, screenshot, commit-log, test-report, receipt, progress-update, uat, handover.
Git commit history is exported to the evidence folder at each progress update **without author names or emails** (`git log --date=iso --format='%h  %ad  %s' --stat > …`).

---

## 14. Report plan (~10–15 pages excluding appendices)
| Section | Exam part | Pages | Main appendix |
|---|---|---|---|
| 1. Introduction & project summary | - | 0.5 | - |
| 2. Project charter | (a) | 1.5 | Signed charter |
| 3. Stakeholders, engagement, roles | (b) | 1.5 | - |
| 4. WBS, schedule, budget | (c) | 3 | Spreadsheets, Gantt print |
| 5. Risk, communication, quality | (d) | 2 | Full risk register |
| 6. Execution & control: progress updates, issue log, changes | (e) | 3 | Updates #1/#2, logs, evidence index |
| 7. Closing | (f) | 2 | Acceptance, handover, expenditure, archive index |
| 8. Key decisions & reflection | (g) | 1 | Decision log |
| **Total** | | **~14.5** | |

---

## 15. Defence preparation (part g)
**Key decisions to be ready to explain** (keep the decision log current):
1. Choosing a deliberately small product to match the exam's emphasis on PM over product sophistication.
2. Deliverable-based WBS and critical path; which tasks have float and why.
3. Budgeting in cash (UGX) and effort (hours); contingency vs management reserve.
4. Holding a 6 h change window instead of spreading slack.
5. Handling changes only through the change log, and treating anything raised before the baseline as initial scope.
6. Drafting the report during the project (risk R03).

**Response framework for an examiner-proposed problem:** (1) clarify what changed; (2) assess impact on scope,
schedule, cost, risk and quality with numbers from the spreadsheets; (3) give 2–3 options; (4) recommend one and
explain the trade-off; (5) say who decides and how it is recorded and communicated.

| Scenario | Prepared response (outline) |
|---|---|
| **Delay**: e.g. lecturer unavailable for UAT until 27 Nov, or 2 days lost to illness | Use the change window first (6 h); re-sequence non-critical tasks (T24, T33, T28); compress the report schedule; remote UAT by screen-share; keep 27 Nov; if still short, drop Should items through the change log and report SPI honestly |
| **Cost increase**: e.g. printing doubles, or hosting becomes required | Contingency (UGX 900) covers small increases; larger ones need the management reserve with lecturer approval; free-tier or local alternatives; record in the reserve log |
| **Scope change**: e.g. add essay marking or paper tests | Impact analysis (section 10.3 pattern); options reject / minimal version / defer; fund from reserve and Could items; lecturer decides; baseline v1.1 |

---

## Version history
| Version | Date | Change |
|---|---|---|
| 0.9 | 11 Nov 2026 | Initial draft from brief (16–29 Nov) |
| 0.9.1 | 11 Nov 2026 | Renamed to Scripted; dashboard & UI polish kept |
| 0.95 | 11 Nov 2026 | Revised against the exam paper: new period 12–25 Nov; smaller product; UGX budget; real-only changes with hypothetical fallback; report, evidence and defence work added |
| 0.96 | 13 Nov 2026 | Renamed to script'd (repo `script-d`); spreadsheet files renamed (D-10) |
| 0.97 | 14 Nov 2026 | Requirements (T06); WBS, schedule, budget, comms and quality reviewed (T07–T10); recovery plan section 4.3 (D-13) |
| **1.0** | **14 Nov 2026** | **Baseline (M1) frozen (T11)** on a Mon–Sat calendar ending Fri 27 Nov (D-14, CR-01 pending); first frozen earlier the same day on the 12–25 Nov calendar, then re-frozen before it was sent; sent to lecturer Sat 14 Nov 19:16 by email with the plan PDF and both spreadsheets (`evidence/2026-11-14/2026-11-14_baseline_email-to-lecturer-redacted.pdf`) |
| **1.1** | **21 Nov 2026** | **Baseline v1.1 (T31, M5; D-19):** CR-02 to CR-05 approved by the lecturer's reply of 20 Nov 08:32 to progress update #1; added as T53–T56 (section 4.4, +8 h, BAC 97.5 → 105.5 h); CP column and section 4.1 corrected from the CPM table (CR-02); M5 recorded; T37 released. Risk review 21 Nov: R04 occurred, R07 raised (I-04) |
