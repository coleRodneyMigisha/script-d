#!/usr/bin/env python3
"""Generate the script'd wireframes (T13) as HTML pages in this folder, plus index.html.

Render to PNG with: docs/wireframes/render.sh
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGO = "../../brand/script-d-wordmark.svg"
LECT_TABS = ["Home", "Topics", "Questions", "Assessments", "Results"]
STU_TABS = ["Home", "Results"]


def page(slug, title, who, tabs, on, body, notes=()):
    tab_html = "".join(f'<a class="{"on" if t == on else ""}">{t}</a>' for t in tabs)
    note_html = "".join(f'<div class="sticky" style="{pos}">{txt}</div>' for pos, txt in notes)
    head = (f'<div class="head"><img src="{LOGO}" alt="script\'d">'
            f'<div class="who">{who}</div></div>') if who is not None else ""
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{title} · script'd wireframe</title>
<link rel="stylesheet" href="paper.css"></head>
<body><div class="sheet">{head}{f'<nav class="tabs">{tab_html}</nav>' if tabs else ''}{note_html}
{body}
</div></body></html>
"""
    (HERE / f"{slug}.html").write_text(html)
    return slug, title


LECT = 'Signed in as <b>Mr. Lecturer</b> · lecturer · <span class="link">sign out</span>'
STU = 'Signed in as <b>student01</b> · student · <span class="link">sign out</span>'

screens = []

# 01 Login (US-01)
screens.append(page("01-login", "Sign in", None, [], None, f"""
<div style="text-align:center; padding-top:56px">
  <img src="{LOGO}" alt="script'd" style="height:120px">
  <p class="pencil">Set it. Write it. Marked in seconds.</p>
</div>
<div style="width:520px; margin:28px auto 0">
  <div class="field"><label>Username</label><div class="blank">student01</div></div>
  <div class="field"><label>Password</label><div class="blank">••••••••</div></div>
  <p class="note-red" style="margin-bottom:0">Invalid username or password.</p>
  <p><span class="stamp">Sign in</span></p>
</div>""", [("left:1014px; top:400px", "<b>US-01</b>. One error message for any wrong username or password; it never says which.")]))

# 02 Lecturer home (US-05, US-09)
screens.append(page("02-lecturer-home", "Lecturer home", LECT, LECT_TABS, "Home", """
<h1>Good morning, Mr. Lecturer</h1>
<h2>Assessments</h2>
<table>
<tr><th>Title</th><th>Type</th><th>Deadline</th><th>Status</th><th>Submitted</th><th></th></tr>
<tr><td class="hand">Week 3 quiz: SQL basics</td><td>Test</td><td>Wed 18 Nov, 17:00</td><td>Published</td><td>12 / 20</td><td><span class="link">results</span></td></tr>
<tr><td class="hand">Assignment 1: ER design</td><td>Assignment</td><td>Fri 20 Nov, 23:59</td><td>Published</td><td>4 / 20</td><td><span class="link">results</span></td></tr>
<tr><td class="hand">Mid-semester exam</td><td>Exam</td><td>Mon 23 Nov, 11:00</td><td class="pencil">Draft</td><td>-</td><td><span class="link">edit</span></td></tr>
</table>
<p><span class="stamp">New assessment</span><span class="link">record this week's topics</span></p>
""", [("left:1014px; top:400px", "<b>Home</b>. The lecturer sees every assessment at a glance: status and how many have submitted.")]))

# 03 Topics (US-03)
screens.append(page("03-topics", "Topics by week", LECT, LECT_TABS, "Topics", """
<h1>Topics covered</h1>
<div class="cols">
<div>
<h2>Week 1</h2><p class="hand">Introduction to databases · Relational model</p>
<h2>Week 2</h2><p class="hand">Entity–relationship modelling</p>
<h2>Week 3</h2><p class="hand">SQL: SELECT, WHERE, ORDER BY <span class="small">(used by 6 questions)</span></p>
</div>
<div>
<h2>Add a topic</h2>
<div class="field"><label>Week</label><div class="blank short">4</div></div>
<div class="field"><label>Topic</label><div class="blank">Joins and subqueries</div></div>
<p><span class="stamp">Add topic</span></p>
<p class="note-red small">A topic used by questions cannot be deleted.</p>
</div></div>
""", [("left:1014px; top:400px", "<b>US-03</b>. Topics listed by week. Deleting a topic in use is refused with a reason.")]))

# 04 Question bank + add question (US-04)
screens.append(page("04-questions", "Question bank", LECT, LECT_TABS, "Questions", """
<h1>Question bank</h1>
<p><span class="small">Filter:</span> <span class="choice">Topic: <u>all</u></span><span class="choice">Type: <u>all</u></span></p>
<table>
<tr><th>Question</th><th>Type</th><th>Topic</th><th>Marks</th></tr>
<tr><td class="hand">Which clause filters rows?</td><td>Multiple choice</td><td>W3 · SQL</td><td>2</td></tr>
<tr><td class="hand">SQL keywords are case-sensitive.</td><td>True / false</td><td>W1 · Intro</td><td>1</td></tr>
<tr><td class="hand">Name the command that removes a table.</td><td>Exact text</td><td>W3 · SQL</td><td>2</td></tr>
<tr><td class="hand">Rows returned by the sample query?</td><td>Numeric ± 0</td><td>W3 · SQL</td><td>2</td></tr>
</table>
<h2>Add a question</h2>
<div class="field"><label>Type</label><div><span class="choice"><span class="circle on"></span>Multiple choice</span><span class="choice"><span class="circle"></span>True / false</span><span class="choice"><span class="circle"></span>Exact text</span><span class="choice"><span class="circle"></span>Numeric ± tolerance</span></div></div>
<div class="field"><label>Question</label><div class="blank">Which clause sorts the result?</div></div>
<div class="field"><label>Options</label><div class="hand"><span class="circle"></span>WHERE &nbsp; <span class="circle on"></span>ORDER BY &nbsp; <span class="circle"></span>GROUP BY &nbsp; <span class="link">+ option</span></div></div>
<div class="field"><label>Topic · Marks</label><div class="blank short">Week 3 · SQL</div><div class="blank short">2</div></div>
<p><span class="stamp">Save question</span></p>
""", [("left:1014px; top:400px", "<b>US-04</b>. The form changes with the type: options (2–6, one correct), true/false, an exact answer, or a number with ± tolerance.")]))

# 05 Assessment builder (US-05)
screens.append(page("05-builder", "Assessment builder", LECT, LECT_TABS, "Assessments", """
<h1>New assessment</h1>
<div class="field"><label>Type</label><div><span class="choice"><span class="circle on"></span>Test</span><span class="choice"><span class="circle"></span>Assignment</span><span class="choice"><span class="circle"></span>Exam</span></div></div>
<div class="field"><label>Title</label><div class="blank">Week 3 quiz: SQL basics</div></div>
<div class="field"><label>Opens · Deadline</label><div class="blank">Mon 16 Nov, 08:00</div><div class="blank">Wed 18 Nov, 17:00</div></div>
<h2>1. Choose topics</h2>
<p class="hand"><span class="box x"></span>W1 Intro &nbsp; <span class="box"></span>W2 ER modelling &nbsp; <span class="box x"></span>W3 SQL</p>
<h2>2. Pick questions from those topics</h2>
<table>
<tr><th></th><th>Question</th><th>Type</th><th>Marks</th></tr>
<tr><td><span class="box x"></span></td><td class="hand">Which clause filters rows?</td><td>Multiple choice</td><td>2</td></tr>
<tr><td><span class="box x"></span></td><td class="hand">SQL keywords are case-sensitive.</td><td>True / false</td><td>1</td></tr>
<tr><td><span class="box x"></span></td><td class="hand">Name the command that removes a table.</td><td>Exact text</td><td>2</td></tr>
<tr><td><span class="box x"></span></td><td class="hand">Rows returned by the sample query?</td><td>Numeric ± 0</td><td>2</td></tr>
<tr><td><span class="box"></span></td><td class="hand">What does a relation contain?</td><td>Exact text</td><td>2</td></tr>
</table>
<p class="right"><b>Total: 7 marks</b></p>
<p><span class="stamp">Save draft</span><span class="stamp red">Publish</span><span class="small">Publishing locks the questions and creates the marking guide.</span></p>
""", [("left:1014px; top:400px", "<b>US-05</b>. Only questions from the chosen topics are offered. The total updates as boxes are ticked.")]))

# 06 Marking guide (US-07)
screens.append(page("06-guide", "Marking guide", LECT, LECT_TABS, "Assessments", """
<h1>Marking guide: Week 3 quiz</h1>
<p class="small">Version 2 · corrected Tue 17 Nov 10:12 · 12 submissions re-marked</p>
<table>
<tr><th>#</th><th>Question</th><th>Correct answer</th><th>Tolerance</th><th>Marks</th><th></th></tr>
<tr><td>1</td><td>Which clause filters rows?</td><td class="hand">WHERE</td><td>-</td><td>2</td><td><span class="link">correct</span></td></tr>
<tr><td>2</td><td>SQL keywords are case-sensitive.</td><td class="hand">False</td><td>-</td><td>1</td><td><span class="link">correct</span></td></tr>
<tr><td>3</td><td>Name the command that removes a table.</td><td class="hand">DROP TABLE</td><td>-</td><td>2</td><td><span class="link">correct</span></td></tr>
<tr><td>4</td><td>Rows returned by the sample query?</td><td class="hand">42</td><td class="hand">± 0</td><td>2</td><td><span class="link">correct</span></td></tr>
</table>
<p class="note-red">Correcting an answer re-marks every submission for that question. Overrides stay as they are.</p>
""", [("left:1014px; top:400px", "<b>US-07</b>. One guide per assessment. A correction raises the version and re-marks automatically.")]))

# 07 Results: class (US-09, US-11)
screens.append(page("07-results", "Results", LECT, LECT_TABS, "Results", """
<h1>Results: Week 3 quiz</h1>
<p><span class="stamp">Export CSV</span><span class="stamp red">Release to students</span><span class="link">dashboard</span></p>
<table>
<tr><th>Student</th><th>Submitted</th><th>Score</th><th>%</th><th></th></tr>
<tr><td class="hand">student01</td><td>Tue 17 Nov 14:02</td><td>6 / 7</td><td>85.7</td><td><span class="link">open script</span></td></tr>
<tr><td class="hand">student02</td><td>Tue 17 Nov 15:40</td><td>7 / 7 <span class="note-red small">(override)</span></td><td>100.0</td><td><span class="link">open script</span></td></tr>
<tr><td class="hand">student03</td><td>Wed 18 Nov 16:59</td><td>3 / 7</td><td>42.9</td><td><span class="link">open script</span></td></tr>
</table>
""", [("left:1014px; top:400px", "<b>US-09, US-11</b>. One row per student; overrides are flagged. CSV export has the same columns.")]))

# 08 One student's script with override (US-09, US-10)
screens.append(page("08-script", "Marked script", LECT, LECT_TABS, "Results", """
<div style="display:flex; justify-content:space-between; align-items:center"><h1>student01 · Week 3 quiz</h1><span class="score">6/7</span></div>
<div class="q"><span class="num">1.</span>Which clause filters rows? <span class="marks">2 marks</span><br>
  <span class="hand">WHERE</span> <span class="tick">✓</span> <span class="note-red">2</span></div>
<div class="q"><span class="num">2.</span>SQL keywords are case-sensitive. <span class="marks">1 mark</span><br>
  <span class="hand">True</span> <span class="cross">✗</span> <span class="note-red">0</span> <span class="small">correct: False</span></div>
<div class="q"><span class="num">3.</span>Name the command that removes a table. <span class="marks">2 marks</span><br>
  <span class="hand">drop table</span> <span class="tick">✓</span> <span class="note-red">2</span></div>
<div class="q"><span class="num">4.</span>Rows returned by the sample query? <span class="marks">2 marks</span><br>
  <span class="hand">42</span> <span class="tick">✓</span> <span class="note-red">2</span></div>
<h2>Override question 2</h2>
<div class="field"><label>New mark (0–1)</label><div class="blank short">1</div></div>
<div class="field"><label>Reason (required)</label><div class="blank">Question was ambiguous for some database engines</div></div>
<p><span class="stamp red">Override</span><span class="small">The automatic mark is kept and shown beside the override.</span></p>
""", [("left:1014px; top:400px", "<b>US-10</b>. Marked like a paper script in red pen. Override needs a reason.")]))

# 09 Dashboard (US-13)
screens.append(page("09-dashboard", "Dashboard", LECT, LECT_TABS, "Results", """
<h1>How the class did: Week 3 quiz</h1>
<h2>Average per question</h2>
<table>
<tr><th>Question</th><th>Average</th><th></th></tr>
<tr><td>1. Which clause filters rows?</td><td>85%</td><td><span class="bar" style="width:255px"></span></td></tr>
<tr><td>2. SQL keywords are case-sensitive.</td><td>40%</td><td><span class="bar" style="width:120px"></span></td></tr>
<tr><td>3. Name the command that removes a table.</td><td>90%</td><td><span class="bar" style="width:270px"></span></td></tr>
<tr><td>4. Rows returned by the sample query?</td><td>60%</td><td><span class="bar" style="width:180px"></span></td></tr>
</table>
<h2>Average per topic</h2>
<table>
<tr><th>Topic</th><th>Average</th><th></th></tr>
<tr><td>W1 Introduction</td><td>40%</td><td><span class="bar" style="width:120px"></span></td> </tr>
<tr><td>W3 SQL</td><td>78%</td><td><span class="bar" style="width:234px"></span></td></tr>
</table>
<p class="note-red">Week 1 introduction needs revisiting.</p>
""", [("left:1014px; top:400px", "<b>US-13</b> (Should). Bars drawn in pencil; the weakest topic is noted in red pen.")]))

# 10 Student home (US-06)
screens.append(page("10-student-home", "Student home", STU, STU_TABS, "Home", """
<h1>Your assessments</h1>
<table>
<tr><th>Title</th><th>Type</th><th>Deadline</th><th>Status</th><th></th></tr>
<tr><td class="hand">Week 3 quiz: SQL basics</td><td>Test</td><td>Wed 18 Nov, 17:00</td><td>Not started</td><td><span class="stamp" style="margin:0">Start</span></td></tr>
<tr><td class="hand">Assignment 1: ER design</td><td>Assignment</td><td>Fri 20 Nov, 23:59</td><td>Submitted</td><td><span class="pencil">awaiting results</span></td></tr>
<tr><td class="hand">Week 2 quiz</td><td>Test</td><td>Fri 13 Nov, 17:00</td><td>Closed</td><td><span class="link">see result</span></td></tr>
</table>
""", [("left:1014px; top:400px", "<b>US-06</b>. Only published assessments appear, each with its deadline and status.")]))

# 11 Take assessment (US-06)
screens.append(page("11-take", "Take assessment", STU, STU_TABS, "Home", """
<div style="display:flex; justify-content:space-between"><h1>Week 3 quiz: SQL basics</h1><p class="note-red" style="margin-top:28px">Closes Wed 18 Nov, 17:00</p></div>
<div class="q"><span class="num">1.</span>Which clause filters rows? <span class="marks">2 marks</span><br>
  <span class="choice"><span class="circle on"></span>WHERE</span><span class="choice"><span class="circle"></span>ORDER BY</span><span class="choice"><span class="circle"></span>GROUP BY</span></div>
<div class="q"><span class="num">2.</span>SQL keywords are case-sensitive. <span class="marks">1 mark</span><br>
  <span class="choice"><span class="circle"></span>True</span><span class="choice"><span class="circle on"></span>False</span></div>
<div class="q"><span class="num">3.</span>Name the command that removes a table. <span class="marks">2 marks</span>
  <div class="field" style="margin:0"><div class="blank">DROP TABLE</div></div></div>
<div class="q"><span class="num">4.</span>Rows returned by the sample query? <span class="marks">2 marks</span>
  <div class="field" style="margin:0"><div class="blank short">42</div></div></div>
<p><span class="stamp red">Submit</span><span class="small">You can submit once. Answers cannot be changed afterwards.</span></p>
""", [("left:1014px; top:400px", "<b>US-06</b>. Each type gets its own input. The server refuses submissions after the deadline.")]))

# 12 Confirmation (US-06)
screens.append(page("12-submitted", "Submitted", STU, STU_TABS, "Home", """
<div style="padding-top:84px; text-align:center">
  <h1>Submitted. Thank you.</h1>
  <p>Week 3 quiz: SQL basics</p>
  <p class="hand">Received Tue 17 Nov 2026 at 14:02:31</p>
  <p><span class="stamp" style="transform:rotate(-6deg); font-size:18px; padding:6px 18px">Received</span></p>
  <p class="pencil">Results appear here when your lecturer releases them.</p>
  <p><span class="link">back to your assessments</span></p>
</div>
""", [("left:1014px; top:400px", "<b>US-06 AC3</b>. Server time on the receipt; answers become read-only.")]))

# 13 Student result (US-12)
screens.append(page("13-my-result", "My result", STU, STU_TABS, "Results", """
<div style="display:flex; justify-content:space-between; align-items:center"><h1>Week 3 quiz: your result</h1><span class="score">6/7</span></div>
<div class="q"><span class="num">1.</span>Which clause filters rows?<br><span class="hand">WHERE</span> <span class="tick">✓</span> <span class="note-red">2/2</span></div>
<div class="q"><span class="num">2.</span>SQL keywords are case-sensitive.<br><span class="hand">True</span> <span class="cross">✗</span> <span class="note-red">0/1</span> <span class="small">correct answer: False</span></div>
<div class="q"><span class="num">3.</span>Name the command that removes a table.<br><span class="hand">drop table</span> <span class="tick">✓</span> <span class="note-red">2/2</span></div>
<div class="q"><span class="num">4.</span>Rows returned by the sample query?<br><span class="hand">42</span> <span class="tick">✓</span> <span class="note-red">2/2</span></div>
<p class="small">85.7% · marked automatically against the marking guide</p>
""", [("left:1014px; top:400px", "<b>US-12</b>. Visible only after release; each answer shown beside the correct one.")]))

index = "".join(f'<li><a href="{s}.html">{s[:2]} · {t}</a> · <a href="png/{s}.png">png</a></li>' for s, t in screens)
(HERE / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>script'd wireframes</title>
<link rel="stylesheet" href="paper.css"></head><body><div class="sheet"><div class="head"><img src="{LOGO}" alt="script'd"></div>
<h1>Wireframes (T13)</h1><p>Every screen is a sheet of ruled paper: printed labels in serif, anything a person writes in ink,
marking in red pen. Yellow notes give the user story behind each screen.</p><ol class="hand">{index}</ol></div></body></html>
""")
print(len(screens), "screens")
