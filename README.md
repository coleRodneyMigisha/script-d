# script'd

A web application for setting, taking and automatically marking course assessments. Built for the SYE3104 Software Project Management practical (Uganda Christian University) as a managed project: plan, baseline, execution, change control and closure are in this repository.

**Status:** version 1.0 (release candidate), November 2026. Flask + SQLite. Synthetic demo data only: no real student data is stored.

## What it does

- **Lecturers** record weekly topics, build a question bank (multiple choice, true/false, exact text, numeric), build tests, assignments and exams from topics, review the marking guide, see results per student and per question, override a mark with a reason, export results as CSV, and release results to students.
- **Students** sign in, see the assessments published for their course units, answer and submit before the deadline, and see their own result once the lecturer releases it.
- **Marking** is automatic, deterministic and immediate on submission. Multiple-choice and true/false match exactly; exact-text answers match after trimming spaces, collapsing inner spaces and ignoring case; numeric answers match within a tolerance. Each question scores full marks or zero. Late submissions are refused by the server.
- **Course units**: a lecturer can add or join units; students see the units they are enrolled in.
- **Sign-up** is by pre-loaded registration number (students like `S24B23/006`, staff like `STAFF/014`); the number's format decides the role.

## Run it

You need Python 3.12 or newer and git. Commands are for Linux or macOS; on Windows use `py -m venv spm_venv` and `spm_venv\Scripts\activate`.

```bash
git clone git@github.com:coleRodneyMigisha/script-d.git
cd script-d
python3 -m venv spm_venv
source spm_venv/bin/activate
pip install -r requirements.txt
python -m scriptd
```

Open <http://127.0.0.1:5000>. The first start creates `instance/scriptd.sqlite` and fills it with demo data. The console prints the demo logins:

| Role | Username | Password |
|---|---|---|
| Lecturer | `lecturer01` or `lecturer02` | `lecturer-demo` |
| Student | `student01` to `student20` | `student-demo` |

To try sign-up, use an unclaimed number such as `S24B23/006` (student) or `STAFF/014` (staff) with a password of at least 8 characters.

To start again from fresh demo data, stop the server (Ctrl+C), delete `instance/scriptd.sqlite`, and run `python -m scriptd` again.

## Test it

```bash
python -m pytest -q
```

All tests should pass (467 at the time of writing). The 30-submission accuracy test is run by `tools/accuracy_run.py` and `tools/accuracy_compare.py` (see `evidence/2026-11-19/`).

## Where things are

| Path | What |
|---|---|
| `scriptd/` | The application (Flask) |
| `tests/` | Automated tests |
| `docs/user-guide.md` | How to use it, for lecturers and students |
| `docs/requirements.md`, `docs/design.md` | Requirements and design |
| `docs/change-log.md`, `docs/issue-log.md`, `docs/decision-log.md`, `docs/status-log.md` | Project control logs |
| `PLAN.md` | The project management plan (baseline v1.1) |
| `evidence/` | Dated evidence of the work |
| `deliverables/` | Schedule and budget workbooks, the report |

## Known limits

- One submission per student per assessment; no save-draft or resubmission.
- Joining a course unit needs no approval from its other lecturers.
- No password reset, and no paper-based assessments.
- Runs locally; it is a managed-project deliverable, not a production service.