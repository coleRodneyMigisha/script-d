# script'd: user acceptance test (UAT)

**Date:** Wed 25 Nov 2026 **Tester:** A / B / C / Lecturer (circle one) **Role you play:** Student / Lecturer
**Address:** http://127.0.0.1:5000 (or the shared screen) **Start time:** ______ **End time:** ______

Read each step, do it, and tick **Pass** or **Fail**. If it fails, write what happened in the "What I saw" box. Do not guess: if you are stuck for more than a minute, write "stuck" and go on. No personal details on this sheet.

## Part 1: Student scenarios (Tester A, B, C)

Use `student01` (Tester A), `student02` (Tester B), `student03` (Tester C). Password: `student-demo`.

| # | Do this | You should see | Pass | Fail | What I saw |
|---|---|---|---|---|---|
| S1 | Sign in with your username and password | Your home page lists your course units | | | |
| S2 | Sign in with a **wrong** password | A clear error; you stay signed out | | | |
| S3 | Open unit CSC2101, then the **Week 3 quiz: SQL basics** | The 5 questions and the deadline | | | |
| S4 | Answer (Tester A): false; Tuples; WHERE; DROP TABLE; 7. Press **Submit** | A confirmation | | | |
| S4B | Answer (Tester B): true; `  TUPLES ` (spaces, capitals); SELECT; `drop  table` (two spaces); 8. Press **Submit** | A confirmation | | | |
| S5 | Try to open the quiz again and submit a second time | Your answers are read-only; no second submission | | | |
| S6 | Look for your result | "Submitted, awaiting results" (the lecturer has not released it) | | | |
| S7 | Try to open `/lecturer/` in the address bar | You are refused (not a lecturer) | | | |
| S8 | After the lecturer releases results (Part 2, L9), open the quiz | Tester A: **9 of 9**. Tester B: **4 of 9**. Each question shows your answer and the correct one | | | |
| S9 | (Tester C) Sign out. Sign up with number `J25B21/012`, a name, and a password of at least 8 characters (twice) | You land on your home page with unit CSC2101 | | | |

## Part 2: Lecturer scenarios (the lecturer, or Tester C as a lecturer)

Use `lecturer01`, password `lecturer-demo`. Choose unit CSC2101.

| # | Do this | You should see | Pass | Fail | What I saw |
|---|---|---|---|---|---|
| L1 | Sign in; choose the unit CSC2101 | The lecturer home page | | | |
| L2 | **Topics:** add Week 7, "Indexing" | The topic appears in the list | | | |
| L3 | **Questions:** add a true/false question on that topic, 1 mark, correct answer "true" | It appears in the list; filter by topic shows it | | | |
| L4 | **Assessments:** make a new **test** with a title, an open time, and a deadline **after** the open time. Choose the topic and tick your question. Publish | The page shows the total marks; publishing succeeds | | | |
| L5 | Try to create an assessment with a deadline **before** the open time | A clear error; nothing is saved | | | |
| L6 | Open **Results** for the Week 3 quiz | One row per student who submitted; averages per question | | | |
| L7 | Open the **marking guide** for the Week 3 quiz; see each correct answer | Only you can see this page | | | |
| L8 | **Override** Tester B's mark on one question: 1 mark, with a reason | The result is flagged "overridden"; the automatic mark is kept | | | |
| L8B | **Correct a guide entry:** change the true/false answer for "SQL keywords are case-sensitive" from false to true | Every submission is re-marked at once; Tester A now loses that mark | | | |
| L8C | Change it back to false | Tester A is back to 9 of 9 | | | |
| L9 | Press **Release results** | Students can now see their results (S8) | | | |
| L10 | **Export CSV** and open it in a spreadsheet | One row per student, with the totals | | | |
| L11 | Add a course unit or join one (unit management) | The unit appears in your list | | | |

## Part 3: Overall

| Question | Answer |
|---|---|
| Could you finish without help? | Yes / Mostly / No |
| Which step confused you most? | |
| Anything slow, ugly or wrong? | |
| Would a lecturer use this? | Yes / Maybe / No |

**Do not write your name.** The sheet is identified by your letter only.

## For the project manager (not for testers)

| Item | Count |
|---|---|
| Scenarios run | |
| Passed first time | |
| Failed (list IDs) | |
| First-run pass rate (target 90%) | |


## Test accounts (synthetic; reset on 24 Nov from the clean seed)

| Who | Username | Password | Used for |
|---|---|---|---|
| Tester A | student01 | student-demo | S1 to S8 (all-correct answers) |
| Tester B | student02 | student-demo | S4B, S8 (4 of 9) |
| Tester C | student03 | student-demo | S9 (sign-up with J25B21/012), then lecturer scenarios if the lecturer is absent |
| Lecturer / lecturer tester | lecturer01 | lecturer-demo | L1 to L11 |
