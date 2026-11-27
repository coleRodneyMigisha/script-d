# Lessons learned: script'd

**Status:** Draft for closure review. This narrative remains provisional until T45 acceptance and handover are completed and the printed UAT feedback has been collected and reviewed. No approval or feedback outcome is implied.

## Schedule planning, delays and recovery

No project work was done on 13 November because of other commitments. This left T06–T13 and the outstanding T06 work unstarted, and SPI fell to 0.31 at the end of the day. A recovery plan was documented on 14 November, using the planned recovery windows and dropping optional T28. SPI later recovered to 0.97 by 21 November, although T36 did not start on its baseline date. The baseline finish was retained, but recovery required deliberate replanning and did not erase every task-date variance. Evidence: `docs/issue-log.md` (I-02), `docs/status-log.md`, and `PLAN.md` sections 4.3 and 4.4.

The main lesson was to respond to a delay rather than spend time mourning the lost day. A lost day changes the available capacity, but it does not automatically make the entire plan unrecoverable. The useful response is to reassess dependencies, protect critical-path work, use available float and reserve deliberately, and make explicit trade-offs. Future plans should include realistic capacity assumptions and a recovery approach that distinguishes improvement in SPI from recovery of individual milestone dates.

## Stakeholder engagement, design and everyday workflows

The lecturer was not on campus for the planned approval meeting, so the charter was sent electronically and a WhatsApp go-ahead was received on 13 November. Before UAT, confirmations were incomplete. UAT eventually ran with Tester A, Tester B and the lecturer, while Tester C did not attend. Evidence: `docs/issue-log.md` (I-01 and I-08), `evidence/2026-11-13/2026-11-13_approval_lecturer-go-ahead-file-note.md`, and `evidence/2026-11-25/`.

UAT taught an important design lesson: a feature can be technically correct and still be awkward if it does not fit naturally into the way people carry out their everyday tasks. Design therefore involves more than arranging screens or making individual controls work. It requires understanding the sequence of actions people already perform, the information they need at each point, and how one part of a workflow connects to the next. Integration is not only between software components; it is also between the application and the users' ordinary working routines. Future design work should validate complete user journeys early, observe where people hesitate, and treat feedback as evidence about the fit between the product and real tasks.

The approval experience also reinforced the need to keep permission to proceed, participation in UAT, and final acceptance as separate decisions. Remote communication helped prevent a stakeholder's absence from stopping all work, but each decision still needs its own dated record and evidence.

## Change control and reserve management

Some scope changes were started before the decision was fully recorded. Later, CR-04 and CR-05 required about 4.5 hours while the 6-hour change reserve had already been committed to schedule recovery. Baseline v1.1 incorporated the approved changes and increased effort BAC from 97.5 to 105.5 hours. Evidence: `docs/issue-log.md` (I-04), `docs/change-log.md`, and `PLAN.md` sections 4.3 and 4.4.

The experience showed why a reserve cannot be treated as available for several competing purposes at once. A change may be technically achievable but still create schedule pressure when the same capacity has already been committed elsewhere. Future work should record the approval before implementation and maintain a clear view of reserve that is committed, available and consumed. The decision record should also make the effect on scope, schedule, cost, risk and quality explicit.

## Verification and defect prevention

Different test stages found different problems. T32 hardening found 10 defects, none Critical or High (I-05). T36 system testing found a Critical defect where correcting a marking guide did not re-mark existing submissions (I-06). T41 found a rounding mismatch against the design rule (I-09). Fixes were followed by regression runs. Evidence: `docs/issue-log.md` (I-05, I-06 and I-09), with dated test reports under `evidence/2026-11-21/`, `evidence/2026-11-23/` and `evidence/2026-11-24/`.

The lesson was that verification needs to happen at several levels. Unit tests check individual rules, while system and integration tests reveal effects that cross page, data and workflow boundaries. Testing should therefore be derived from acceptance criteria and should include boundary cases and changes to previously stored information, not only a successful first-time journey. Regression evidence should be retained after fixes.

## UAT preparation and evidence

UAT ran on 25 November with two student testers and the lecturer. Replacement feedback sheets were subsequently prepared and printed for further feedback collection. That additional feedback has not yet been collected and reviewed, so no conclusion about it is recorded here. Evidence: `docs/issue-log.md` (I-08), `docs/status-log.md`, `evidence/2026-11-25/`, and the replacement UAT sheets generated by `tools/generate_uat_pdfs.py`.

The process demonstrated that usability is best assessed by observing whether people can complete meaningful tasks, not simply by confirming that a page loads or a control responds. It also showed the importance of allowing enough time to gather written feedback after a session. Attendance, observed outcomes, written comments and their eventual disposition should be tracked separately. A printed feedback form is not evidence that feedback has been completed, and feedback should inform evaluation rather than trigger unapproved development.

## Daily records, accountability and project control

The project used a daily status log, issue log, change log, decision log, dated evidence folders and linked schedule and budget workbooks. The 26 November status entry was not completed at the time and has now been reconstructed from the schedule workbook. No substantial evidence was captured for that day, so the status record states that limitation rather than implying that supporting evidence exists. Evidence: `docs/status-log.md`, `docs/issue-log.md`, `docs/change-log.md`, `docs/decision-log.md`, and `deliverables/`.

Daily logging taught an important lesson about accountability. Recording what was planned, what was completed, the time used, the issues encountered and the next actions makes progress visible and creates a basis for honest decisions. It also makes omissions visible. When records are delayed, details become harder to reconstruct and the risk of relying on memory increases. The practical lesson is to complete the logs at the end of each working day, reconcile them against the schedule and budget, and clearly label any later reconstruction or correction.

## Final review still required

- Add lessons arising from the printed UAT feedback after it has actually been collected and reviewed.
- Revisit stakeholder engagement and acceptance after T45, using the actual acceptance decision and handover record.
- Check every evidence path and statement against the final archive before marking T47 complete.
- Keep implementation frozen. Feedback is for evaluation and documentation only unless a separate change is explicitly approved.
