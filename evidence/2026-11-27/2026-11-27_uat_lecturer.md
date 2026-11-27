# Replacement UAT: Lecturer

**Date:** Fri 27 Nov 2026 | **Role:** Lecturer | **Account:** `lecturer01` / `lecturer-demo`  
**App:** http://127.0.0.1:5000

Use a separate private browser window. The project manager verifies the signed-in username is `lecturer01` before L1. Select CSC2101 for assessment, topic, question, and results scenarios. Work unaided. If stuck for more than one minute, record it and continue. Mark exactly one result per step: Pass, Fail, or Inconclusive. Do not record real student details.

| ID | Action | Expected result | Pass | Fail | Inconclusive | Observation |
|---|---|---|---|---|---|---|
| L1 | Sign in and choose CSC2101. | Lecturer dashboard shows the selected unit. | | | | |
| L2 | Open Topics. Add Week 7, Indexing. | Sticky-note help precedes the form; Indexing appears under Week 7. | | | | |
| L3 | Open Question bank. Add a 1-mark true/false question under Indexing with answer True. Include bold and italic emphasis. | Topic is first and required. Question is saved under Indexing; only supported bold/italic formatting is rendered. | | | | |
| L4 | Create and publish a test using Indexing and the new question. Set opening before closing. | Date labels and East Africa Time are clear, total marks are correct, publishing succeeds, and results are not released. | | | | |
| L5 | Try saving another assessment with closing time equal to or earlier than opening. | Clear validation error; invalid assessment is not saved. | | | | |
| L6 | Open Results for Week 3 quiz: SQL basics. | Submitted students, scores, percentages, marking-guide, CSV, and release actions are discoverable. | | | | |
| L7 | Open the marking guide. | Lecturer sees correct answers and an explanation that corrections re-mark submissions while preserving overrides. | | | | |
| L8 | Override one of Tester B's marks with a valid mark and reason. | Override is flagged, automatic mark remains available, and blank reason is refused. | | | | |
| L8B | Change the guide answer for SQL keywords are case-sensitive from false to true. | Existing submissions are re-marked; manual override remains. | | | | |
| L8C | Change that guide answer back to false. | Existing submissions are re-marked again; Tester A returns to 9 of 9, subject to any separate override. | | | | |
| L9 | Release results for the quiz. | Released state is clear, release action disappears, and students can see their own released results. | | | | |
| L10 | Download the quiz CSV and open it in a spreadsheet. | CSV opens and contains one row per submitted student with username, final score, total, percentage, and submission time. | | | | |
| L11 | Open Course units. Create a new unit with a unique code and name. | New unit appears in the list and its creator teaches it. | | | | |
| L12 | Sign out of lecturer01. Sign in as lecturer02 / lecturer-demo, open Course units, and join CSC2205, which is not initially in this lecturer's list. | CSC2205 appears in lecturer02's list; duplicate join is prevented; interface explains that approval is not required. | | | | |
| L13 | Sign back in as lecturer01 and return to the dashboard. | Unit management is on its own page; dashboard retains course cards and setup guidance without Add/Join forms. | | | | |
| L14 | Switch course units. Open Topics, Question bank, and Assessments for each. | Unit-specific content follows the selected unit and is not mixed. | | | | |
| L15 | Sign out and open student Gradebook and Calendar URLs directly. | Lecturer access to student-only pages is refused. | | | | |

## Overall feedback

| Question | Response |
|---|---|
| Could you finish without help? | Yes / Mostly / No |
| Most confusing step? | |
| Anything slow, unclear, or visually awkward? | |
| Other observations? | |

**Lecturer observations:**
