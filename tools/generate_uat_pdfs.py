#!/usr/bin/env python3
"""Build branded, printable replacement UAT sheets.

Run from the repository root:
    spm_venv/bin/python tools/generate_uat_pdfs.py

Requires ReportLab:
    spm_venv/bin/pip install reportlab

The PDFs are generated beside the Markdown source sheets in
evidence/2026-11-27/. This script does not create or record test results.
"""
from pathlib import Path
import sys

try:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT, TA_CENTER
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    )
except ImportError:
    sys.exit(
        "ReportLab is required. Install it in the project environment with:\\n"
        "  spm_venv/bin/pip install reportlab"
    )

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = ROOT / "evidence" / "2026-11-27"
LOGO = ROOT / "brand" / "header-logo.png"
DATE_LABEL = "Friday 27 November 2026"

# Match the project letterhead used by the baseline plan PDFs.
INK = colors.HexColor("#1B2A4A")
INK_SOFT = colors.HexColor("#5A6478")
PAPER = colors.HexColor("#FBFAF6")
RULE = colors.HexColor("#BFD1E6")
PALE_BLUE = colors.HexColor("#E9EEF6")
WHITE = colors.white

STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(
    name="UATBody", parent=STYLES["BodyText"], fontName="Helvetica",
    fontSize=8, leading=10, textColor=INK, spaceAfter=0,
))
STYLES.add(ParagraphStyle(
    name="UATHeader", parent=STYLES["UATBody"], fontName="Helvetica-Bold",
    textColor=INK,
))
STYLES.add(ParagraphStyle(
    name="UATTitle", parent=STYLES["Title"], fontName="Helvetica-Bold",
    fontSize=18, leading=21, alignment=TA_LEFT, textColor=INK, spaceAfter=2,
))
STYLES.add(ParagraphStyle(
    name="UATMeta", parent=STYLES["UATBody"], fontSize=8,
    leading=10, textColor=INK_SOFT,
))
STYLES.add(ParagraphStyle(
    name="UATSection", parent=STYLES["Heading2"], fontName="Helvetica-Bold",
    fontSize=10, leading=12, textColor=INK, spaceBefore=5, spaceAfter=4,
))
STYLES.add(ParagraphStyle(
    name="UATSmall", parent=STYLES["UATBody"], fontSize=7.5, leading=9,
    textColor=INK_SOFT,
))


def para(text, style="UATBody"):
    return Paragraph(text, STYLES[style])


STUDENT_COMMON = [
    ("S1", "Sign in with the account shown above.",
     "Home lists the course units available to this account."),
    ("S2", "Sign out, then try the correct username with a wrong password.",
     "A generic error appears and the account remains signed out."),
    ("S3", "Sign in correctly. Open CSC2101, then Week 3 quiz: SQL basics.",
     "Assessment identity, 5 questions, and deadline are clear."),
]
STUDENT_TAIL = [
    ("S5", "Reopen the quiz and try to change or resubmit answers.",
     "Answers are read-only; a second submission is refused."),
    ("S6", "Before release, look for the quiz result and Gradebook entry.",
     "Mark and correct answers remain hidden; awaiting-release status is clear."),
    ("S7", "Open /lecturer/ directly in the address bar.",
     "Access is refused; no lecturer content is shown."),
    ("S8", "After lecturer step L9, reopen the quiz result.",
     "Result shows the expected score, submitted answers, and correct answers."),
    ("S9", "Open Gradebook before and after release.",
     "No score before release. After release, only this student's released mark and result link appear."),
    ("S10", "Open Calendar and review dates and statuses.",
     "Only assessments for enrolled units appear, in opening-date order, with status and East Africa Time."),
    ("S11", "Review student navigation and open a course unit.",
     "Gradebook and Calendar are discoverable; lecturer-only labels are absent; assessment cards identify type, question count, marks, lecturer, and dates."),
]

TESTERS = [
    {
        "filename": "2026-11-27_uat_testerA.pdf",
        "title": "Tester A",
        "account": "student01 / student-demo",
        "intro": (
            "Use a separate private browser window. Verify the signed-in username is "
            "<b>student01</b> before S1. Work unaided. If stuck for more than one minute, "
            "record it and continue. Mark exactly one result per step. Do not record personal details."
        ),
        "rows": STUDENT_COMMON + [
            ("S4", "Answer in the displayed order: WHERE; false; DROP TABLE; 7; Tuples. Submit once.",
             "A submission confirmation appears.")
        ] + STUDENT_TAIL,
    },
    {
        "filename": "2026-11-27_uat_testerB.pdf",
        "title": "Tester B",
        "account": "student02 / student-demo",
        "intro": (
            "Use a separate private browser window. Verify the signed-in username is "
            "<b>student02</b> before S1. Work unaided. If stuck for more than one minute, "
            "record it and continue. Mark exactly one result per step. Do not record personal details."
        ),
        "rows": STUDENT_COMMON + [
            ("S4", "Answer in the displayed order: SELECT; true; DROP TABLE; 8; TUPLES. Submit once.",
             "A submission confirmation appears.")
        ] + STUDENT_TAIL,
    },
]

LECTURER_ROWS = [
    ("L1", "Sign in and choose CSC2101.", "Lecturer dashboard shows the selected unit."),
    ("L2", "Open Topics. Add Week 7, Indexing.", "Sticky-note help precedes the form; Indexing appears under Week 7."),
    ("L3", "Open Question bank. Add a 1-mark true/false question under Indexing, answer True, with bold and italic emphasis.",
     "Topic is first and required. Question is saved under Indexing; only supported bold/italic formatting is rendered."),
    ("L4", "Create and publish a test using Indexing and the new question. Set opening before closing.",
     "Date labels and East Africa Time are clear, total marks are correct, publishing succeeds, and results are not released."),
    ("L5", "Try saving another assessment with closing time equal to or earlier than opening.",
     "Clear validation error; invalid assessment is not saved."),
    ("L6", "Open Results for Week 3 quiz: SQL basics.",
     "Submitted students, scores, percentages, guide, CSV, and release actions are discoverable."),
    ("L7", "Open the marking guide.",
     "Lecturer sees correct answers and an explanation that corrections re-mark submissions while preserving overrides."),
    ("L8", "Override one of Tester B's marks with a valid mark and reason.",
     "Override is flagged, automatic mark remains available, and blank reason is refused."),
    ("L8B", "Change the guide answer for SQL keywords are case-sensitive from false to true.",
     "Existing submissions are re-marked; manual override remains."),
    ("L8C", "Change that guide answer back to false.",
     "Existing submissions are re-marked again; Tester A returns to 9 of 9, subject to any separate override."),
    ("L9", "Release results for the quiz.",
     "Released state is clear, release action disappears, and students can see their own released results."),
    ("L10", "Download the quiz CSV and open it in a spreadsheet.",
     "CSV opens and contains one row per submitted student with username, final score, total, percentage, and submission time."),
    ("L11", "Open Course units. Create a new unit with a unique code and name.",
     "New unit appears in the list and its creator teaches it."),
    ("L12", "Sign out of lecturer01. Sign in as lecturer02 / lecturer-demo, open Course units, and join CSC2205, which is not initially in this lecturer's list.",
     "CSC2205 appears in lecturer02's list; duplicate join is prevented; interface explains approval is not required."),
    ("L13", "Sign back in as lecturer01 and return to the dashboard.",
     "Unit management is on its own page; dashboard retains course cards and setup guidance without Add/Join forms."),
    ("L14", "Switch course units. Open Topics, Question bank, and Assessments for each.",
     "Unit-specific content follows the selected unit and is not mixed."),
    ("L15", "Sign out and open student Gradebook and Calendar URLs directly.",
     "Lecturer access to student-only pages is refused."),
]


def draw_letterhead(canvas, document):
    """Draw the same restrained logo, rule and footer used by project documents."""
    canvas.saveState()
    page_width, page_height = document.pagesize

    if LOGO.exists():
        logo = ImageReader(str(LOGO))
        logo_width = 36 * mm
        logo_height = logo_width * 836 / 2000
        canvas.drawImage(
            logo, document.leftMargin, page_height - 17 * mm - logo_height,
            width=logo_width, height=logo_height, preserveAspectRatio=True,
            mask="auto",
        )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(INK_SOFT)
    canvas.drawRightString(
        page_width - document.rightMargin, page_height - 11 * mm,
        "SYE3104 Software Project Management",
    )
    canvas.setFont("Helvetica-Bold", 8)
    canvas.setFillColor(INK)
    canvas.drawRightString(
        page_width - document.rightMargin, page_height - 15 * mm,
        "User acceptance test",
    )

    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.7)
    canvas.line(
        document.leftMargin, page_height - 22 * mm,
        page_width - document.rightMargin, page_height - 22 * mm,
    )
    canvas.line(
        document.leftMargin, 13 * mm,
        page_width - document.rightMargin, 13 * mm,
    )
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(INK_SOFT)
    canvas.drawString(
        document.leftMargin, 8.5 * mm,
        "script'd  |  Uganda Christian University, Advent 2026",
    )
    canvas.restoreState()


class NumberedCanvas:
    """Small canvas adapter that adds 'Page X of Y' after all pages are known."""

    def __new__(cls, *args, **kwargs):
        from reportlab.pdfgen.canvas import Canvas

        class _NumberedCanvas(Canvas):
            def __init__(self, *c_args, **c_kwargs):
                super().__init__(*c_args, **c_kwargs)
                self._saved_page_states = []

            def showPage(self):
                self._saved_page_states.append(dict(self.__dict__))
                self._startPage()

            def save(self):
                total = len(self._saved_page_states)
                for state in self._saved_page_states:
                    self.__dict__.update(state)
                    self.setFont("Helvetica", 7.5)
                    self.setFillColor(INK_SOFT)
                    self.drawRightString(
                        self._pagesize[0] - 9 * mm, 8.5 * mm,
                        f"Page {self._pageNumber} of {total}",
                    )
                    Canvas.showPage(self)
                Canvas.save(self)

        return _NumberedCanvas(*args, **kwargs)


def build_pdf(filename, title, account, intro, rows):
    path = OUTPUT_DIR / filename
    document = SimpleDocTemplate(
        str(path), pagesize=landscape(A4),
        rightMargin=9 * mm, leftMargin=9 * mm,
        topMargin=27 * mm, bottomMargin=18 * mm,
        title=f"script'd Replacement UAT - {title}",
        author="script'd project team",
    )

    table_data = [[
        para("ID", "UATHeader"), para("Action", "UATHeader"),
        para("Expected result", "UATHeader"), para("Pass", "UATHeader"),
        para("Fail", "UATHeader"), para("Inconclusive", "UATHeader"),
        para("What I saw", "UATHeader"),
    ]]
    for scenario_id, action, expected in rows:
        table_data.append([
            para(scenario_id, "UATHeader"), para(action), para(expected),
            para("[ ]"), para("[ ]"), para("[ ]"), para(""),
        ])

    table = Table(
        table_data,
        colWidths=[12*mm, 60*mm, 73*mm, 12*mm, 12*mm, 21*mm, 76*mm],
        repeatRows=1,
        hAlign="LEFT",
    )
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PALE_BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), INK),
        ("LINEBELOW", (0, 0), (-1, 0), 1, INK),
        ("GRID", (0, 1), (-1, -1), 0.35, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ALIGN", (3, 1), (5, -1), "CENTER"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, PAPER]),
    ]))

    feedback_data = [
        [para("Could you finish without help?", "UATHeader"), para("Yes / Mostly / No")],
        [para("Most confusing step?", "UATHeader"), para("")],
        [para("Anything slow, unclear, or visually awkward?", "UATHeader"), para("")],
        [para("Other observations?", "UATHeader"), para("")],
    ]
    feedback = Table(
        feedback_data, colWidths=[65*mm, 203*mm],
        rowHeights=[8*mm, 10*mm, 10*mm, 10*mm],
    )
    feedback.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.45, RULE),
        ("BACKGROUND", (0, 0), (0, -1), PALE_BLUE),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
    ]))

    story = [
        para("script'd Replacement User Acceptance Test", "UATTitle"),
        para(f"<b>{title}</b>  |  {DATE_LABEL}  |  {account}", "UATMeta"),
        Spacer(1, 3*mm),
        para(intro),
        Spacer(1, 3*mm),
        table,
        Spacer(1, 4*mm),
        para("Overall feedback", "UATSection"),
        feedback,
        Spacer(1, 3*mm),
        para("<b>Tester observations:</b>", "UATHeader"),
        Spacer(1, 12*mm),
    ]
    document.build(story, onFirstPage=draw_letterhead, onLaterPages=draw_letterhead,
                   canvasmaker=NumberedCanvas)
    print(f"Created {path.relative_to(ROOT)}")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for tester in TESTERS:
        build_pdf(**tester)
    build_pdf(
        filename="2026-11-27_uat_lecturer.pdf",
        title="Lecturer",
        account="lecturer01 / lecturer-demo",
        intro=(
            "Use a separate private browser window. Verify the signed-in username is "
            "<b>lecturer01</b> before L1. Select CSC2101 for assessment, topic, question, "
            "and results scenarios. Work unaided. If stuck for more than one minute, "
            "record it and continue. Mark exactly one result per step. Do not record real student details."
        ),
        rows=LECTURER_ROWS,
    )
    print("Done. These are blank test sheets, not completed UAT evidence.")


if __name__ == "__main__":
    main()
