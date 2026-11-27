#!/usr/bin/env bash
# Assemble the report with tables and figures kept beside their discussion.
# Export an editable branded DOCX and a compact, colour-styled LuaLaTeX PDF.
set -euo pipefail
cd "$(dirname "$0")/.."

REPORT_DIR="deliverables/report"
TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT

{
  cat <<'COVER'
## Software Project Management Report

**Course:** SYE3104 Software Project Management  
**Institution:** Uganda Christian University  
**Prepared by:** Cole Rodney Migisha  
**Project period:** 12–27 November 2026  
**Report date:** 27 November 2026  
**Baseline:** v1.1

**Submission status:** Prepared for submission. The report, editable workbooks and evidence folder are not recorded as submitted until the submission is made.

\newpage

COVER

  cat <<'CONTENTS'
# Table of Contents

1. Introduction and project summary
2. Project charter (part a)
3. Stakeholders, engagement and roles (part b)
4. WBS, schedule and budget (part c)
   - 4.1 Work breakdown structure
   - 4.2 Schedule
   - 4.3 Budget
5. Risk, communication and quality (part d)
   - 5.1 Risk register
   - 5.2 Communication plan
   - 5.3 Quality plan and acceptance criteria
6. Execution and control (part e)
   - How the work was run
   - Progress against the baseline
   - Issues and corrective action
   - Change control
   - UAT, release and test evidence
   - Evidence references
7. Closing (part f)
   - Acceptance
   - Handover
   - Planned versus actual
   - Lessons learned
   - Archive index
8. Defence (part g)
   - Project summary and key decisions
   - Schedule and cost control
   - Change control and learning
   - Responses to examiner scenarios
   - Evidence and defence integrity
9. Appendices and supporting evidence

\newpage

CONTENTS

  cat "$REPORT_DIR/sections_a-d.md"
  printf '\n\n'
  cat "$REPORT_DIR/section_e.md"
  printf '\n\n'
  cat "$REPORT_DIR/section_f.md"
  printf '\n\n'
  cat "$REPORT_DIR/section_g.md"

  cat <<'APPENDICES'

\newpage

# Appendices and supporting evidence

The following editable and supporting records accompany the report in the submission folder.

| Appendix | Supporting material | Repository location |
|---|---|---|
| A | Charter and lecturer approval evidence | docs/charter-for-approval.pdf; evidence/2026-11-13/; evidence/2026-11-16/ |
| B | WBS and WBS dictionary | PLAN.md, section 3 |
| C | Linked schedule, Gantt and Progress/EVM | deliverables/script-d_Schedule.xlsx |
| D | Activity-on-node network diagram and CPM table | docs/network/ |
| E | Itemised budget and reserve log | deliverables/script-d_Budget.xlsx |
| F | Risk register and risk-review records | PLAN.md, section 7 |

**Additional project records**

- Progress updates #1 and #2, with redacted email records.
- Issue log, change log, decision log and daily status log.
- UAT script, original and replacement feedback sheets, and reconciled UAT results summary.
- Dated regression, hardening, system-test and accuracy-test evidence.
- User guide, lessons-learned record, expenditure statement, handover record and archive index.
- Source code and README for the local academic demonstration.

Original unredacted email exports containing personal contact details are not included in the Git repository or submission evidence folder. The archive index records the retained evidence and its limitations.

APPENDICES
} > "$REPORT_DIR/final-report.md"

# Keep every table and figure in its original narrative position in the report.
# The helper is retained in the repository for optional appendix-only exports,
# but is deliberately not part of this build.
python3 tools/md_tables_for_pdf.py \
  "$REPORT_DIR/final-report.md" "$TMP_DIR/final-report-docx.md" 105

pandoc "$TMP_DIR/final-report-docx.md" \
  --standalone --columns=60 \
  --variable fontsize=12pt \
  --resource-path="$REPORT_DIR:." \
  -o "$TMP_DIR/script-d-final-report.docx"

python3 brand/brand_docx.py \
  "$TMP_DIR/script-d-final-report.docx" \
  "$TMP_DIR/script-d-final-report-branded.docx" \
  "Final project report"

# Give the PDF a purpose-built centred title page. The DOCX keeps its Markdown
# cover, which brand_docx.py formats and supplies with the centred logo header.
python3 - "$REPORT_DIR/final-report.md" "$TMP_DIR/final-report-pdf.md" <<'PY'
from pathlib import Path
import sys

source = Path(sys.argv[1]).read_text(encoding="utf-8")
marker = "# Table of Contents"
if marker not in source:
    raise SystemExit("ERROR: could not find the report contents marker.")
body = source.split(marker, 1)[1]
cover = r"""
\begin{titlepage}
\centering
\vspace*{12mm}
\includegraphics[width=0.34\textwidth]{brand/header-logo.png}\par
\vspace{22mm}
{\Huge\bfseries\color{scriptNavy} Software Project Management Report\par}
\vspace{10mm}
{\Large\color{scriptBlue} SYE3104 Software Project Management\par}
\vspace{8mm}
{\large Uganda Christian University\par}
\vfill
{\large\bfseries Prepared by\par}
{\large Cole Rodney Migisha\par}
\vspace{7mm}
{\normalsize Project period: 12–27 November 2026\par}
{\normalsize Report date: 27 November 2026\par}
{\normalsize Baseline: v1.1\par}
\vfill
{\small Prepared for submission\par}
\end{titlepage}
"""
Path(sys.argv[2]).write_text(cover + "\n" + marker + body, encoding="utf-8")
PY

# Size PDF table columns by their content instead of the equal widths implied
# by the "|---|---|---|" separator rows in the markdown. Short columns (ID, P,
# I, Score, Level, Owner) stay narrow; text columns (Risk, Response) get the
# space. Applies to the PDF build only; the DOCX build is untouched.
cat > "$TMP_DIR/table-widths.lua" <<'LUA'
local function len(s) return utf8.len(s) or #s end

function Table(tbl)
  local ncols = #tbl.colspecs

  -- Only touch tables pandoc has already given explicit (equal) widths.
  -- Tables with zero widths are auto-sized by LaTeX and are left alone.
  local fixed = false
  for _, spec in ipairs(tbl.colspecs) do
    if type(spec[2]) == "number" and spec[2] > 0 then fixed = true end
  end
  if not fixed then return nil end

  local total, longest, rows_seen = {}, {}, 0
  for i = 1, ncols do total[i] = 0; longest[i] = 0 end

  local function scan(rows)
    for _, row in ipairs(rows) do
      rows_seen = rows_seen + 1
      for i, cell in ipairs(row.cells) do
        if i <= ncols then
          local text = pandoc.utils.stringify(cell.contents)
          total[i] = total[i] + len(text)
          for word in text:gmatch("%S+") do
            if len(word) > longest[i] then longest[i] = len(word) end
          end
        end
      end
    end
  end

  scan(tbl.head.rows)
  for _, body in ipairs(tbl.bodies) do scan(body.body) end
  scan(tbl.foot.rows)
  if rows_seen == 0 then return nil end

  local weights, sum = {}, 0
  for i = 1, ncols do
    local avg = math.min(total[i] / rows_seen, 40)  -- cap very long text columns
    local w = math.max(avg, longest[i] + 2, 4)      -- never narrower than longest word
    weights[i] = w
    sum = sum + w
  end
  for i = 1, ncols do
    tbl.colspecs[i] = { tbl.colspecs[i][1], weights[i] / sum }
  end
  return tbl
end
LUA

pandoc "$TMP_DIR/final-report-pdf.md" \
  --from=markdown+raw_tex+link_attributes+header_attributes \
  --standalone --columns=60 \
  --lua-filter="$TMP_DIR/table-widths.lua" \
  --pdf-engine=lualatex \
  --include-in-header=tools/report-lualatex-header.tex \
  --variable fontsize=10.5pt \
  --variable papersize=a4 \
  --resource-path="$REPORT_DIR:." \
  -o "$TMP_DIR/script-d-final-report.pdf"

cp "$TMP_DIR/script-d-final-report-branded.docx" \
  "$REPORT_DIR/script-d-final-report.docx"
cp "$TMP_DIR/script-d-final-report.pdf" \
  "$REPORT_DIR/script-d-final-report.pdf"

PDF="$REPORT_DIR/script-d-final-report.pdf"
TOTAL_PAGES=$(pdfinfo "$PDF" | awk '/^Pages:/{print $2}')
pdftotext -layout "$PDF" "$TMP_DIR/final-report.txt"

python3 - "$TMP_DIR/final-report.txt" "$TOTAL_PAGES" "$PDF" <<'PY'
from pathlib import Path
import sys

text_path, total_text, pdf_path = sys.argv[1:]
pages = [
    " ".join(page.split())
    for page in Path(text_path).read_text(encoding="utf-8").split("\f")
    if page.strip()
]
appendix_page = next(
    (
        index
        for index, page in enumerate(pages)
        if "The following editable and supporting records accompany the report" in page
    ),
    None,
)
total_pages = int(total_text)
if appendix_page is None:
    print("ERROR: could not locate the appendix start in extracted PDF text.", file=sys.stderr)
    raise SystemExit(1)

main_pages = appendix_page
print(
    f"{pdf_path}: {main_pages} main-report pages; "
    f"{total_pages} pages including appendices"
)
if not 10 <= main_pages <= 15:
    print(
        "ERROR: main report must be 10–15 pages excluding appendices. "
        "Review the narrative and layout; no content was automatically deleted.",
        file=sys.stderr,
    )
    raise SystemExit(1)
PY

echo "Built:"
ls -lh "$REPORT_DIR/script-d-final-report.pdf" \
       "$REPORT_DIR/script-d-final-report.docx"
