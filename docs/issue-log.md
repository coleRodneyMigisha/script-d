# Issue log: script'd

An **issue** is something that has already happened and needs action: a defect, a blocker, a delay, a price
difference. A **risk** that occurs moves here from the risk register, with its risk ID noted. Each issue is logged the day it is found.

Severity: **Critical** (blocks a Must feature, gives wrong marks, or blocks a milestone) · **High** · **Medium** · **Low**.
Type: defect · blocker · schedule · cost · stakeholder · other.

| ID | Date raised | Description | Type | Severity | Related risk / task | Owner | Action | Due | Status | Date closed | Evidence |
|---|---|---|---|---|---|---|---|---|---|---|---|
| I-01 | 2026-11-12 | Lecturer (sponsor) not on campus on approval day; in-person approval meeting (T03) not possible | stakeholder / schedule | High | R05 / T03, T04 (critical path) | Student (PM) | Send charter by email and request written approval; continue T05 and draft T06 at risk. Charter (signed by PM) emailed Fri 13 Nov 02:10. If no reply by 16:00 Fri, inform lecturer that baseline is held and escalate per comms plan | 2026-11-13 | Closed | 2026-11-13 | evidence/2026-11-13/ (sent email; signed charter `2026-11-13_approval_charter-signed-by-pm.pdf`; lecturer go-ahead `2026-11-13_approval_lecturer-go-ahead-file-note.md`). **Closure (recorded 14 Nov):** the lecturer replied on WhatsApp on Fri 13 Nov 04:22 that he had seen the documents and the student could proceed; he requested no changes. Approval came by WhatsApp, not by email or signature (see D-12) |
| I-02 | 2026-11-14 | The student did no project work on Fri 13 Nov (other commitments), so all Day-2 tasks (T07–T13) and T06 from Day 1 remained unstarted; SPI ≈ 0.37 at end of 13 Nov | schedule | Critical | R02, R06 / T06–T13 (critical path; M1 baseline due 13 Nov) | Student (PM) | Carry T06–T13 to 14 Nov ahead of T14–T16; replan in T08 (fast-track, use the 6 h reserve T34–T35, drop Could items if needed); report the slip to the lecturer in the baseline email (T11). **14 Nov:** recovery plan approved (D-13, PLAN.md section 4.3): baseline kept, reserve T34–T35 used, T28 dropped; close when back on baseline dates (Mon 23 Nov; was 21 Nov before the Mon–Sat calendar, D-14) | 2026-11-23 | Open | | Planner (13 Nov tasks marked Not done); this log |
| I-03 | 2026-11-19 | Two T23 tests failed at step 5 because the CSRF token extraction helper returned no match; subsequent test runs passed | testing | Low | T23 | Student (PM) | Investigate the failures, resolve the test failures, and rerun the affected tests and full suite. Steps 6 and 7 passed; results-link and unit-link tests also passed (197 tests) | 2026-11-19 | Closed | 2026-11-19 | `evidence/2026-11-19/2026-11-19_test-report_t23-step5.txt` and subsequent T23 test reports. Root cause not conclusively established from commit history; no application-code defect confirmed. |
| | | | | | | | | | | | |

Example of a filled row (format only, not real data):
`| I-XX | 2026-11-12 | Lecturer meeting moved from 11:00 to 14:00 | schedule | Medium | R05 / T03 | Student | Swap T03–T04 with T05; no change to end of day | 2026-11-12 | Closed | 2026-11-12 | evidence/2026-11-12/…email.pdf |`
