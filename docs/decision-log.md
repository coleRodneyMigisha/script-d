# Decision log: Scripted

Every significant management decision: what was decided, what else was considered, and why. This log is the main
source for the defence (exam part g). Add a row the day the decision is made.

| ID | Date | Decision | Options considered | Reason | Decided by | Evidence / reference |
|---|---|---|---|---|---|---|
| D-01 | 2026-11-11 | Project period set to Thu 12 – Wed 25 Nov 2026 (14 calendar days), starting the day of lecturer approval | Start 16 Nov (original draft); start 12 Nov | Exam allows 14 days; starting with the approval meeting gives the full window for execution | Student (PM) | PLAN.md v0.95; `evidence/2026-11-11/` |
| D-02 | 2026-11-11 | Product scope reduced to a small version (objective-question auto-marking, results, dashboard, UI polish); short-answer marking made optional | Full original scope (~55 h build); reduced scope (~40 h build) | Exam judges PM performance over product sophistication; frees time for report and evidence (risk R03) | Student (PM) | PLAN.md §1.5, §0 |
| D-03 | 2026-11-11 | Analytics dashboard and UI polish kept in scope | Defer both; keep both | Student's preference; both are small (2 h each) and improve the UAT experience | Student (PM) | PLAN.md §1.5 |
| D-04 | 2026-11-11 | Paper-based assessments kept out of scope and treated as a change only if genuinely raised after the baseline; otherwise a labelled hypothetical analysis | Build it as a pre-planned "mid-project change"; real-only; hypothetical only | Exam requires actual changes to be recorded truthfully and hypothetical ones to be clearly labelled | Student (PM) | Exam part (e); PLAN.md §10 |
| D-05 | 2026-11-11 | Budget in UGX for cash items (printing only, planned at 500/page) plus effort in hours; 15% contingency; UGX 6,000 management reserve | Hours only; cash only; cash + hours | Exam asks for an itemised budget with contingency; student has no data or transport costs; labour is unpaid | Student (PM) | `deliverables/Scripted_Budget.xlsx` |
| D-06 | 2026-11-11 | Hold a 6 h change window (20 Nov) as management reserve instead of spreading slack across days | Spread slack; single reserve window | Keeps the critical path visible and gives one clear place to absorb an approved change or slippage | Student (PM) | PLAN.md §4.1 |
| D-07 | 2026-11-11 | Stack: Flask + SQLite + server-rendered templates | Node/Express + React; Flask + SQLite | Fastest solo build in the time box; no separate front-end build | Student (PM) | PLAN.md §12.3 |
| | | | | | | |
