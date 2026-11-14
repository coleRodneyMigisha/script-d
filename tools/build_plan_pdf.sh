#!/usr/bin/env bash
# Build docs/baseline-v1.0-plan.pdf from PLAN.md: proportional table widths (no split words), letterhead, A4 landscape.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d)
python3 tools/md_tables_for_pdf.py PLAN.md "$T/plan.md" 165
pandoc "$T/plan.md" --columns=60 -o "$T/plan.docx"
python3 brand/brand_docx.py "$T/plan.docx" "$T/baseline-v1.0-plan.docx" "Baseline v1.0 project plan"
python3 tools/docx_landscape.py "$T/baseline-v1.0-plan.docx"
soffice --headless --convert-to pdf --outdir "$T" "$T/baseline-v1.0-plan.docx" >/dev/null
cp "$T/baseline-v1.0-plan.pdf" docs/baseline-v1.0-plan.pdf
echo "docs/baseline-v1.0-plan.pdf: $(pdfinfo docs/baseline-v1.0-plan.pdf | awk '/Pages/{print $2}') pages"
