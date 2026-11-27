# Design: data model and marking rules (script'd v1.0)

| Field | Value |
|---|---|
| Task | T12 (WBS 2.1 Design pack), critical path |
| Status | v1.0, 14 Nov 2026; marking decisions (punctuation counts, plain numbers only, deadline inclusive) confirmed by the student |
| Source | `docs/requirements.md` (US-01 – US-15, NFR-01 – NFR-05, assumptions A-01 – A-04) |
| Used by | T14 (models and seed data), T21 (marking guide), T22 (marking engine and unit tests), T25 (accuracy test) |

This document fixes two things before the build starts: the tables the application stores, and the rules the engine
uses to mark each answer. Every rule traces to a user story, so the tests in T22 and T25 can check it directly.

## 1. Data model

### 1.1 Entity–relationship diagram

```mermaid
erDiagram
    USER ||--o{ QUESTION : "writes (lecturer)"
    USER ||--o{ ASSESSMENT : "sets (lecturer)"
    USER ||--o{ SUBMISSION : "makes (student)"
    TOPIC ||--o{ QUESTION : tags
    QUESTION ||--o{ OPTION : "has (MCQ only)"
    ASSESSMENT }o--o{ TOPIC : "drawn from (ASSESSMENT_TOPIC)"
    ASSESSMENT ||--|{ ASSESSMENT_QUESTION : contains
    QUESTION ||--o{ ASSESSMENT_QUESTION : "used in"
    ASSESSMENT ||--o| MARKING_GUIDE : "has one"
    MARKING_GUIDE ||--|{ GUIDE_ENTRY : lists
    QUESTION ||--o{ GUIDE_ENTRY : "answered by"
    ASSESSMENT ||--o{ SUBMISSION : receives
    SUBMISSION ||--|{ ANSWER : holds
    QUESTION ||--o{ ANSWER : "answered in"

    USER {
        int id PK
        string username UK
        string password_hash
        string role "lecturer | student"
        string display_name
    }
    TOPIC {
        int id PK
        int week "1-15"
        string title "required, max 100"
    }
    QUESTION {
        int id PK
        int topic_id FK
        int created_by FK
        string type "mcq | true_false | exact_text | numeric"
        text body
        int marks "at least 1"
        string correct_answer "true/false, text or number; null for mcq"
        decimal tolerance "numeric only, default 0"
    }
    OPTION {
        int id PK
        int question_id FK
        int position "1-6"
        string text
        bool is_correct "exactly one per question"
    }
    ASSESSMENT {
        int id PK
        int created_by FK
        string type "test | assignment | exam"
        string title
        datetime opens_at "UTC"
        datetime deadline "UTC, after opens_at"
        string status "draft | published"
        bool results_released
    }
    ASSESSMENT_QUESTION {
        int assessment_id PK, FK
        int question_id PK, FK
        int position
    }
    MARKING_GUIDE {
        int id PK
        int assessment_id FK, UK
        int version "starts at 1"
        datetime updated_at
    }
    GUIDE_ENTRY {
        int id PK
        int guide_id FK
        int question_id FK
        string correct_answer "option id, true/false, text or number"
        decimal tolerance
        int marks
    }
    SUBMISSION {
        int id PK
        int assessment_id FK
        int student_id FK
        datetime submitted_at "server time, UTC"
        int total_marks
    }
    ANSWER {
        int id PK
        int submission_id FK
        int question_id FK
        string response
        int auto_marks
        int guide_version "version used to mark"
        int override_marks "null unless overridden"
        string override_reason
        datetime overridden_at
    }
```

`ASSESSMENT_TOPIC` (assessment_id, topic_id) is the link table behind the many-to-many relation between assessments and
topics.

Course units and registration numbers (CR-03, CR-04, CR-05): `COURSE_UNIT` (`code` unique, `name`) with link tables
`LECTURER_UNIT` and `ENROLMENT` (user, unit). `REGISTRATION_NUMBER` (`number` unique, `role`, `claimed_by_id` unique
FK to `USER`, null until claimed) is the pre-loaded list; link table `REGISTRATION_UNIT` gives the units a student
number enrols in on sign-up. The new user's `username` is the number.

### 1.2 Design decisions

| # | Decision | Reason | Story |
|---|---|---|---|
| DM-1 | One `USER` table with a `role` column | Two roles share login; role checks guard every route | US-01, US-02 |
| DM-2 | No `COURSE` table (**reversed by CR-03**: `COURSE_UNIT` exists) | v1.0 served one course | A-04 |
| DM-3 | MCQ options in their own table; the correct option carries `is_correct` | Holds 2–6 options and lets the engine compare option ids, not text | US-04 |
| DM-4 | The marking guide copies each question's answer, tolerance and marks when the lecturer publishes | The lecturer can correct the guide without changing the question bank, and every submission is marked against one fixed guide | US-07 |
| DM-5 | `MARKING_GUIDE.version` rises by one at each correction; each answer records the version that marked it | Shows which answers a correction re-marked | US-07 AC3 |
| DM-6 | Unique key on (`assessment_id`, `student_id`) in `SUBMISSION` | One submission per student per assessment | US-06 AC4, A-02 |
| DM-7 | `override_marks` kept beside `auto_marks` | Override never destroys the automatic mark, and re-marking never touches an override | US-10 |
| DM-8 | All times stored in UTC; pages show East Africa Time (UTC+3) | Server timestamps stay unambiguous | US-06 AC3, AC5 |
| DM-9 | Totals stored on `SUBMISSION` and recomputed after every marking or override | Results pages and CSV export read one value | US-09, US-11 |

### 1.3 Integrity rules (enforced by the application and tested in T32)

1. A published assessment's questions and topics are locked; only its guide entries can change.
2. A guide entry's `marks` equals the question's `marks` at publication.
3. `ANSWER.question_id` must belong to the submission's assessment.
4. An override lies between 0 and the question's marks and always has a reason.
5. Deleting a topic that a question uses is refused (US-03 AC3).

## 2. Marking rules

### 2.1 General rules

- **R-1 All or nothing.** Each question scores its full marks or 0; the engine gives no partial credit and no negative
  marks (A-03).
- **R-2 Blank scores 0.** An unanswered question, or a response that is empty after trimming, scores 0.
- **R-3 Determinism.** Marking is a pure function of the guide entry and the response: no clock, randomness or
  database state. The same input always gives the same mark (NFR-03).
- **R-4 Timing.** The engine marks each submission as soon as the server stores it (US-08 AC1).
- **R-5 Final mark.** For each answer, the final mark is `override_marks` when set, otherwise `auto_marks`.
- **R-6 Totals.** A submission's total is the sum of its final marks. Percentage = total ÷ assessment marks × 100,
  rounded half-up to one decimal place.

### 2.2 Rules by question type

| Type | Response stored | Correct when | Examples (✓ correct, ✗ wrong) |
|---|---|---|---|
| Multiple choice | Option id | The id equals the guide's correct option id | ✓ option 3 when 3 is correct; ✗ any other option |
| True/false | `true` or `false` | The value equals the guide's value | ✓ `true` for true; ✗ `false` for true |
| Exact text | Text as typed | The normalised response equals the normalised answer (rule N below) | Answer "Kampala": ✓ "kampala", ✓ " Kampala ", ✗ "Kampla", ✗ "Kampala city" |
| Numeric | Text as typed | The response parses as a number *r* and \|*r* − *a*\| ≤ *t* (answer *a*, tolerance *t*) | *a* = 9.81, *t* = 0.01: ✓ "9.8", ✓ "9.82", ✗ "9.7", ✗ "nine" |

**Rule N (text normalisation).** The engine trims leading and trailing spaces, collapses each run of inner spaces to
one space and compares the results case-insensitively (Unicode case folding). It does not forgive spelling mistakes,
punctuation or extra words (confirmed by the student on 14 Nov).

**Numeric parsing.** The engine accepts an optional sign, digits and one decimal point ("-3", "0.5", "12."). It rejects
thousands separators, fractions and words, and scores them 0. It compares with exact decimal arithmetic, not
floating point, so that 9.82 − 9.81 ≤ 0.01 holds exactly.

### 2.3 Corrections and re-marking

When the lecturer corrects a guide entry after students have submitted (US-07 AC3):

1. The guide's version rises by one.
2. The engine re-marks every answer to that question and records the new version.
3. Answers with an override keep their override; only `auto_marks` changes (US-10 AC3).
4. The engine recomputes the totals of every affected submission.

### 2.4 Submission timing

- The server accepts a submission when `opens_at` ≤ server time ≤ `deadline`, and rejects it otherwise, whatever the
  page shows (US-06 AC5).
- A second submission by the same student is rejected (DM-6).
- Students see marks only after the lecturer releases results (US-12).

## 3. Test cases for T22 and T25

The unit tests in T22 cover every row below; the 30-submission accuracy test in T25 draws on the same cases.

| ID | Type | Guide | Response | Expected |
|---|---|---|---|---|
| MT-01 | MCQ | option 2 | option 2 | full marks |
| MT-02 | MCQ | option 2 | option 4 | 0 |
| MT-03 | MCQ | option 2 | (blank) | 0 |
| MT-04 | True/false | true | true | full marks |
| MT-05 | True/false | true | false | 0 |
| MT-06 | Exact text | Kampala | "  kampala " | full marks |
| MT-07 | Exact text | Kampala | "KAMPALA" | full marks |
| MT-08 | Exact text | Lake Victoria | "lake   victoria" | full marks |
| MT-09 | Exact text | Kampala | "Kampla" | 0 |
| MT-10 | Exact text | Kampala | "Kampala." | 0 |
| MT-11 | Numeric | 9.81, tol 0.01 | "9.82" | full marks |
| MT-12 | Numeric | 9.81, tol 0.01 | "9.83" | 0 |
| MT-13 | Numeric | 42, tol 0 | "42.0" | full marks |
| MT-14 | Numeric | 42, tol 0 | "1,000" | 0 |
| MT-15 | Numeric | -3, tol 0.5 | "-2.5" | full marks |
| MT-16 | Any | (any) | same input marked twice | identical marks |
| MT-17 | Re-mark | guide corrected | answer with override | override unchanged; auto mark updated |
| MT-18 | Timing | deadline 17:00 | submitted 17:00:01 | rejected by the server |

## 4. Visual style (wireframes, T13)

The application looks like sheets of ruled paper written in ink, matching the script'd signature logo. The wireframes
in `docs/wireframes/` (PNG copies in `docs/wireframes/png/`) show all 13 screens.

| Element | Rule |
|---|---|
| Page | A sheet of ruled paper (blue rules every 28 px, red margin line, punched holes) on a warm desk background |
| Text | One handwriting face (Caveat) for every word, including text a user types into a field |
| Hierarchy | Weight and colour only: labels in light ink (#4A5A7A, regular), written entries in dark ink (#1B2A4A, semi-bold), headings in dark ink (bold) |
| Marking | Red pen (#C0392B): ticks, crosses, marks per question and a circled total |
| Buttons | Rubber stamps in a printed face (Lora, capitals), tilted slightly; red stamps for actions that cannot be undone (Publish, Submit, Release, Override) |
| Navigation | Index tabs on the right edge of the sheet; the current page's tab is yellow |
| Inputs | Dotted lines to write on, not boxes |
