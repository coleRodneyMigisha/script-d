# script'd user guide

You can use script'd as a **lecturer** (Part 1) or as a **student** (Part 2). Open the address your lecturer or administrator gives you; on your own computer it is http://127.0.0.1:5000.

## Part 1: Lecturers

### 1.1 Sign in or sign up
1. Open the address. You see the landing page with **Sign in** and **Sign up**.
2. Sign in with your username (or registration number) and password.
3. Or sign up: enter your staff registration number (like `STAFF/014`), a display name, a password of at least 8 characters, and the password again. Only numbers on the pre-loaded list work, and each works once.
4. You see the lecturer home page.

### 1.2 Choose, add or join a course unit
1. If you teach several units, choose the one you are setting for. The line under the tabs shows the current unit; click **change** to switch.
2. To add a unit: use **Add a course unit** and give a code and a name. The code must be new.
3. To join an existing unit: use **Join a course unit** and pick it from the list.

### 1.3 Record topics
1. Open **Topics**. Add a topic with a week number (1 to 15) and a title (up to 100 characters).
2. Edit a topic or delete it. A topic that questions use cannot be deleted; the page says so.

### 1.4 Build the question bank
1. Open **Questions** and add a question: text, type, topic, marks (a whole number, at least 1) and the correct answer.
2. Types: **multiple choice** (2 to 6 options, one correct), **true/false**, **exact text**, **numeric** (with a tolerance, default 0).
3. Filter the list by topic and type.

### 1.5 Build and publish an assessment
1. Open **Assessments**, then **New**. Choose type (test, assignment or exam), title, open date-time and deadline (after the open time).
2. Choose one or more topics; tick the questions to include. The page shows the total marks.
3. Publish. The system checks the marking guide is complete (every question has an answer). A published assessment's questions are locked.

### 1.6 Review the marking guide
1. Open the assessment's **marking guide**. It lists each question's correct answer and marks. Only lecturers can see it.
2. To correct an entry, change the answer or marks and save. **Every student's answers are re-marked straight away.** Manual overrides are kept.

### 1.7 See results, override marks, export, release
1. Open the assessment's **Results**. You see each student's score, total and percentage, and the average mark and percentage per question.
2. Open a student's result to see each question, their answer, the correct answer and the marks given.
3. To override one answer's marks, enter the marks (0 up to the question's maximum) and a reason. The result is flagged as overridden and the automatic mark is kept.
4. Export the results as CSV from the results page (one row per student).
5. Press **Release results** when you want students to see their results. Until then they see "Submitted, awaiting results".
6. The submitted_at column in the CSV is in UTC; the pages show East Africa Time (UTC+3).

## Part 2: Students

### 2.1 Sign in or sign up
1. Sign in with your registration number or username and password.
2. Or sign up with your registration number (like `S24B23/006`), a display name and a password (at least 8 characters, entered twice). Only numbers on the university's list work.
3. You see your home page with your course units.

### 2.2 Take and submit an assessment
1. Open a course unit. It lists the tests and assignments published for you.
2. Open an assessment. Answer each question: pick an option, choose true or false, type text, or type a number.
3. Press **Submit**. You see a confirmation. You can submit **once**; after that your answers are read-only.
4. After the deadline you cannot open or submit the form.

### 2.3 See your result
1. Until the lecturer releases results you see "Submitted, awaiting results".
2. After release, open the assessment to see your score and, for each question, your answer and the correct answer.

## Common messages
| Message | Meaning | What to do |
|---|---|---|
| Invalid username or password | One of the two is wrong (the page does not say which) | Check and try again |
| Registration number not accepted | Not on the list, already used, or the wrong format | Check the number; ask your lecturer or administrator |
| 403 | You do not have access to that page | Go back to your home page |
| 404 | The page does not exist | Go back to your home page |