# Evidence folder: script'd (SYE3104 practical)

One folder per working day: `evidence/YYYY-MM-DD/`.
File names: `YYYY-MM-DD_<type>_<short-description>.<ext>`

Types: approval · email · meeting · screenshot · commit-log · test-report · receipt · progress-update · uat · handover · planning

Rules
- Save evidence on the day it happens. Never back-date or edit it afterwards; add a new dated note instead.
- Include no personal data: no student numbers, phone numbers, third-party emails or faces. Testers are "Tester A/B/C".
- Export the git log at each progress update **without names or emails**:
  `git log --date=iso --format='%h  %ad  %s' --stat > evidence/<date>/<date>_commit-log_progress.txt`

Folders
- `2026-11-11/`: pre-period planning drafts (prepared the day before the 14-day period; disclosed in the report)
- `2026-11-16/`: the lecturer's written go-ahead on the charter (email of 16 Nov 08:10), recorded 17 Nov; the original PDF stays out of git
