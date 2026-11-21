# Requirements: script'd v1.0

| Field | Value |
|---|---|
| Task | T06 (WBS 2.1 Design pack), critical path |
| Status | **v1.0, 14 Nov 2026**, reviewed and accepted by the PM (A-01–A-04 and US-12 confirmed); based on the charter approved 13 Nov (I-01, D-12) |
| Source | PLAN.md section 1.3 objectives, section 1.5 scope (MoSCoW), section 8.2 acceptance criteria |
| Used by | T12 (ERD + marking rules), T13 (wireframes), T14–T25 (build), T40/T43 (UAT script) |

Format: *As a <role>, I want <goal>, so that <benefit>.* Each story has numbered acceptance criteria (AC) that are
testable and feed the UAT script (T40). Priority follows the charter's MoSCoW. Anything not listed here is out of
scope (PLAN.md section 1.5); new ideas go to the change log, not into this file.

## Roles
- **Lecturer**: creates course content, questions, assessments and marking guides; reviews, overrides and exports results.
- **Student**: takes assessments and sees their own results.
- Accounts are seeded with synthetic data, and a person can also sign up with a registration number from a pre-loaded list (CR-05; reverses assumption A-01).

## User stories

### Epic E1: Accounts & access (Must, T14–T15, objective O2/O4)
**US-01 Log in** (changed by CR-05, 21 Nov)**.** As a lecturer or student, I want to log in with my username (or registration number) and password, so that I see only the
pages for my role.
1. A valid login takes a lecturer to the lecturer dashboard and a student to the student dashboard.
2. An invalid login shows "Invalid username or password" and does not reveal which one was wrong.
3. The system stores passwords hashed, never in plain text.
4. Log out ends the session; the back button then shows the login page.
5. (Changed by CR-05, 21 Nov.) The landing page offers Sign in and Sign up. Sign up asks for a registration number,
   a display name, a password and its confirmation.
6. The format of the registration number decides the role: students `S24B23/006` (intake S, J or M, two-digit year,
   programme code, three-digit number); lecturers `STAFF/014`.
7. Only a number on the pre-loaded list can sign up, once. A number that is not listed, already claimed, or listed
   with a role that does not match its format is refused with one message that does not say which.
8. The password has at least 8 characters and must match its confirmation. The number becomes the username.
9. After sign-up the user is signed in and sent to their role's home; a student is enrolled in the units the list
   gives for that number, and a lecturer starts with no units.

**US-15 Add and join course units (CR-04, 21 Nov).** As a lecturer, I want to add a course unit or join an existing
one, so that I can set for the units I teach.
1. The lecturer home page has "Add a course unit" (code and name, both required, code unique ignoring case) and the
   creator teaches the new unit.
2. "Join a course unit" lists the units I do not teach yet; joining twice is refused. Joining needs no approval from
   the unit's other lecturers (known limitation).
3. A student cannot reach either form (HTTP 403); both need the CSRF token.

**US-02 Role-based access.** As a lecturer, I want students blocked from lecturer pages and from other students'
data, so that marking guides and results stay confidential (risk R07).
1. A student opening any lecturer URL gets HTTP 403 (or is redirected to their dashboard).
2. A student cannot open another student's submission or result, even by changing the ID in the URL.
3. A student never sees a marking guide or correct answer before the deadline has passed and marking is released.
4. A user who is not logged in is redirected to login from every page except login itself.

### Epic E2: Course content (Must, T16, O1)
**US-03 Record topics per week.** As a lecturer, I want to record the topics covered in each week of my course, so
that I can build assessments from what was actually taught.
1. The lecturer can add, edit and delete a topic with a week number (1–15) and a title (required, ≤ 100 characters).
2. The page lists topics by week.
3. The system refuses to delete a topic that a question uses and shows a clear message saying why.

### Epic E3: Question bank (Must, T17, O1)
**US-04 Add questions tagged by topic.** As a lecturer, I want to add questions of four types tagged with a topic,
so that I can reuse them in assessments.
1. Supported types: **multiple choice** (one correct option, 2–6 options), **true/false**, **exact text**, and
   **numeric** (with a tolerance, ± absolute value, default 0).
2. Each question has text, a type, a topic, marks (whole number ≥ 1) and its correct answer.
3. Form validation: missing fields, an MCQ with no correct option, or a non-numeric numeric answer is rejected with a message.
4. Questions can be filtered by topic and type.

### Epic E4: Assessment builder (Must, T18, O1)
**US-05 Build an assessment from topics.** As a lecturer, I want to create a test, assignment or exam by choosing
topics and questions, so that assessments match the course content.
1. The lecturer sets type (test / assignment / exam), title, open date-time and deadline (deadline after open time).
2. The lecturer picks one or more topics; the system offers only questions from those topics, and the lecturer selects which to include.
3. The system shows total marks, equal to the sum of the included questions' marks.
4. Students see an assessment only once it is **published**; a published assessment's questions are locked.
5. All three types can be created (UAT evidence for O1).

### Epic E5: Student submission (Must, T20, O2)
**US-06 Take and submit.** As a student, I want to see open assessments, answer them and submit before the
deadline, so that my work is marked.
1. The student dashboard lists published assessments with their deadline and status (not started / submitted / closed).
2. The student answers each question in a form that matches its type (radio buttons, true/false, text box, number box).
3. On submit, the system stores the submission with a server timestamp and shows the student a confirmation.
4. **One submission per student per assessment**; after submitting, answers are read-only (assumption A-02).
5. After the deadline, the form cannot be opened or submitted; the server rejects any submit request that arrives after the deadline, so hiding the form in the UI is not enough (O2: late submissions blocked).

### Epic E6: Marking guide & auto-marking (Must, T21–T22, O3)
**US-07 One marking guide per assessment.** As a lecturer, I want a single marking guide per assessment, so that
every submission is marked against the same answers.
1. The guide is built from each question's correct answer and marks; the lecturer can review and correct it.
2. The system refuses to publish an assessment whose guide is incomplete (a question without an answer).
3. Correcting the guide after marking re-marks all affected submissions (acceptance criterion section 8.2, T36).

**US-08 Automatic marking.** As a lecturer, I want every submission marked automatically, so that I do not mark each
script by hand.
1. Each submission is marked as soon as it is submitted.
2. Rules: MCQ and true/false = exact option match; exact text = match after trimming spaces, collapsing inner
   spaces and ignoring case; numeric = |answer − correct| ≤ tolerance. Each question scores full marks or 0.
3. Marking is deterministic: marking the same submission twice gives the same result.
4. Accuracy: **100% agreement** with hand-marking on the 30-submission test set (T25/T27).

### Epic E7: Results (Must, T23, O4)
**US-09 View results.** As a lecturer, I want results per student and per question, so that I can see how the class did.
1. A results table lists every student who submitted, their score, total and percentage.
2. Opening a student's result shows each question, their answer, the correct answer and marks given.

**US-10 Override a mark.** As a lecturer, I want to override the mark for a question, so that I can correct
cases the rules cannot judge.
1. The lecturer can change the marks for one answer (0 to the question's maximum) and must enter a reason.
2. Overridden marks are flagged in the results, and the original automatic mark is kept.
3. Re-marking (US-07 AC3) does not overwrite a manual override.

**US-11 Export CSV.** As a lecturer, I want to export results as CSV, so that I can use them in a spreadsheet.
1. Export gives one row per student: username, score, total, percentage, submitted-at.
2. The file opens correctly in LibreOffice Calc / Excel.

**US-12 Students see own results.** As a student, I want to see my own result after marking is released, so that I
get feedback quickly.
1. The lecturer releases results per assessment; before release the student sees "Submitted, awaiting results".
2. After release the student sees their score and, per question, their answer and the correct answer.

### Epic E8: Dashboard (Should, T24)
**US-13 Results dashboard.** As a lecturer, I want per-question and per-topic averages, so that I can see which
topics the class found hard.
1. For an assessment, the dashboard shows the average % per question and per topic.
2. Values match a hand calculation on the seed data.

### Epic E9: Quality (Should, T32–T33)
**US-14 Validation, hardening and accessibility.** As any user, I want clear errors and usable pages, so that the
system is reliable and easy to use.
1. Every form validates on the server and shows the error next to the field.
2. Pages have labels for all inputs, work with the keyboard only, and remain usable at 360 px width.
3. Testers finish "take and submit a test" without help (≥ 2 of 3, section 8.2).

### Epic E10: Short-answer marking (Could, T28, only if SPI ≥ 1 on 19 Nov; dropped by D-13)
**US-15 Keyword marking.** As a lecturer, I want short answers marked by keywords with partial credit, so that more
question types can be automated.
1. The lecturer enters a mark for each keyword; the answer gets the sum of marks for the keywords found (capped at the maximum).

## Non-functional requirements
| ID | Requirement | Measure |
|---|---|---|
| NFR-01 | Runs locally: Flask + SQLite, one command to start (D-07) | README steps work on a clean machine |
| NFR-02 | Synthetic data only, no real student data (R10) | Seed script; T48 check |
| NFR-03 | Deterministic marking | Same input → same result (section 8.2) |
| NFR-04 | Response time on seed data | Each page loads in < 1 s locally |
| NFR-05 | Data integrity | Submissions and marks survive a restart (stored in SQLite, not memory) |

## Assumptions to confirm (raised by this task)
| ID | Assumption | Why it matters |
|---|---|---|
| A-01 | Accounts are seeded; no self-registration or password reset | **Reversed by CR-05 (21 Nov)**: sign-up with a pre-loaded registration number is now built; password reset stays out |
| A-02 | One submission per student per assessment; no resubmission or save-draft | Simplifies E5 and marking |
| A-03 | All-or-nothing marks per objective question (no negative marking) | Matches "rule-based marking" in the charter |
| A-04 | A single course is enough for v1.0 (one lecturer, several students) | **Reversed by CR-03 (17 Nov, approved 21 Nov)**: course units, several lecturers per unit |

## Traceability
| Objective | Stories | Built in | Verified in |
|---|---|---|---|
| O1 Content + assessments | US-03, US-04, US-05 | T16–T18 | T43 UAT |
| O2 Online submission, deadline | US-01, US-02, US-06 | T15, T20 | T32, T43 |
| O3 Auto-marking, 100% accuracy | US-07, US-08 | T21–T22 | T25, T27, T36 |
| O4 Review, override, export | US-09 – US-12 | T23 | T43 |
| Should / Could scope | US-13, US-14, US-15 | T24, T32–T33, T28 | T36, T43 |
