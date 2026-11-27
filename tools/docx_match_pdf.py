#!/usr/bin/env python3
"""Restyle the branded report DOCX so it matches the compact PDF layout.

Usage: docx_match_pdf.py IN.docx OUT.docx

Run it after brand_docx.py. It changes layout only (never wording, except the
cover's status line, which is shortened to match the PDF cover):
  * A4 page with ~1.6 cm side margins (matches the PDF and the header/footer
    tab stops at 10100 twips)
  * 10.5 pt body text, 9.5 pt table text, tighter paragraph spacing
  * table columns sized by content instead of equal widths, tighter cell padding
  * centred cover page like the PDF title page
"""
import re
import sys
import zipfile
from xml.sax.saxutils import escape

PAGE_W, PAGE_H = 11906, 16838          # A4 in twips
MARGIN_LR = 903                         # text width = 10100 twips
MARGIN_T, MARGIN_B = 1700, 1134
TEXT_W = PAGE_W - 2 * MARGIN_LR         # 10100

BODY_SZ = 21        # 10.5 pt
TABLE_SZ = 19       # 9.5 pt
CELL_V = 40         # cell top/bottom padding (twips)
CELL_H = 85         # cell left/right padding (twips)
CHAR_TW = 135       # approx. twips per character at 9.5 pt Inter (bold headers included)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def text_of(xml):
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))


def table_widths(rows):
    """rows: list of list of cell strings -> list of column widths (twips)."""
    n = max(len(r) for r in rows)
    total = [0] * n
    longest = [0] * n
    for r in rows:
        for i, c in enumerate(r):
            total[i] += len(c)
            for w in c.split():
                longest[i] = max(longest[i], len(w))
    weight = []
    for i in range(n):
        avg = min(total[i] / len(rows), 40)
        weight.append(max(avg, 4))   # share by content; longest-word minimum enforced below
    s = sum(weight)
    widths = [TEXT_W * w / s for w in weight]

    # never narrower than the longest word (+ padding)
    mins = [longest[i] * CHAR_TW + 2 * CELL_H for i in range(n)]
    for _ in range(5):
        short = [i for i in range(n) if widths[i] < mins[i]]
        if not short:
            break
        for i in short:
            widths[i] = mins[i]
        fixed = sum(widths[i] for i in short)
        rest = [i for i in range(n) if i not in short]
        rest_total = sum(widths[i] for i in rest)
        if not rest or rest_total <= 0:
            break
        scale = (TEXT_W - fixed) / rest_total
        for i in rest:
            widths[i] *= scale
    widths = [int(round(w)) for w in widths]
    widths[-1] += TEXT_W - sum(widths)
    return widths


def restyle_table(tbl):
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl, re.S)
    grid = []
    for r in rows:
        cells = re.findall(r"<w:tc>.*?</w:tc>", r, re.S)
        grid.append([text_of(c) for c in cells])
    widths = table_widths(grid)

    # table width and grid
    tbl = re.sub(r'<w:tblW [^>]*/>', f'<w:tblW w:type="dxa" w:w="{TEXT_W}" />', tbl, count=1)
    tbl = re.sub(
        r"<w:tblGrid>.*?</w:tblGrid>",
        "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}" />' for w in widths) + "</w:tblGrid>",
        tbl, count=1, flags=re.S,
    )

    # per-cell widths
    def fix_row(m):
        row = m.group(0)
        idx = [0]

        def fix_cell(cm):
            cell = cm.group(0)
            i = idx[0]
            idx[0] += 1
            w = widths[min(i, len(widths) - 1)]
            tcw = f'<w:tcW w:w="{w}" w:type="dxa" />'
            if "<w:tcPr>" in cell:
                cell = re.sub(r"<w:tcW [^>]*/>", "", cell)
                cell = cell.replace("<w:tcPr>", "<w:tcPr>" + tcw, 1)
            else:
                cell = cell.replace("<w:tc>", "<w:tc><w:tcPr>" + tcw + "</w:tcPr>", 1)
            return cell

        return re.sub(r"<w:tc>.*?</w:tc>", fix_cell, row, flags=re.S)

    tbl = re.sub(r"<w:tr[ >].*?</w:tr>", fix_row, tbl, flags=re.S)

    # tighter cell padding and 9.5 pt text
    tbl = re.sub(
        r"<w:tblCellMar>.*?</w:tblCellMar>",
        f'<w:tblCellMar><w:top w:w="{CELL_V}" w:type="dxa" /><w:start w:w="{CELL_H}" w:type="dxa" />'
        f'<w:bottom w:w="{CELL_V}" w:type="dxa" /><w:end w:w="{CELL_H}" w:type="dxa" /></w:tblCellMar>',
        tbl, count=1, flags=re.S,
    )
    if len(rows) <= 22:
        # keep short tables together on one page: keepNext on every row but the last
        parts = re.split(r"(?=<w:tr[ >])", tbl)
        for k in range(1, len(parts) - 1):
            parts[k] = parts[k].replace('<w:pStyle w:val="Compact" />', '<w:pStyle w:val="Compact" /><w:keepNext />')
        tbl = "".join(parts)
    tbl = re.sub(r'<w:sz w:val="\d+" />', f'<w:sz w:val="{TABLE_SZ}" />', tbl)
    tbl = re.sub(r'<w:szCs w:val="\d+" />', f'<w:szCs w:val="{TABLE_SZ}" />', tbl)
    return tbl


# --------------------------------------------------------------------------
# cover page
# --------------------------------------------------------------------------
def run(text, sz, color, bold=False):
    b = "<w:b /><w:bCs />" if bold else ""
    return (
        f'<w:r><w:rPr>{b}<w:rFonts w:ascii="Inter" w:hAnsi="Inter" /><w:sz w:val="{sz}" />'
        f'<w:color w:val="{color}" /></w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
    )


def para(runs, before=0, after=0):
    return (
        f'<w:p><w:pPr><w:pStyle w:val="Compact" /><w:spacing w:before="{before}" w:after="{after}" />'
        f'<w:jc w:val="center" /></w:pPr>{runs}</w:p>'
    )


def rebuild_cover(doc):
    m = re.search(
        r'(<w:bookmarkStart w:id="\d+" w:name="software-project-management-report" />)(.*?)(<w:bookmarkEnd w:id="\d+" />)',
        doc, re.S,
    )
    if not m:
        print("WARNING: cover not found; cover left unchanged", file=sys.stderr)
        return doc
    paras = re.findall(r"<w:p>.*?</w:p>", m.group(2), re.S)
    if len(paras) < 2:
        print("WARNING: unexpected cover structure; cover left unchanged", file=sys.stderr)
        return doc

    title = text_of(paras[0]) or "Software Project Management Report"
    # "Label: value" lines separated by <w:br/> in the second paragraph
    lines = re.split(r"<w:br />|<w:br/>", paras[1])
    info = {}
    for ln in lines:
        t = text_of(ln).strip()
        if ":" in t:
            k, v = t.split(":", 1)
            info[k.strip()] = v.strip()

    NAVY, BLUE, GREY = "1B2A4A", "4F7DBE", "243047"
    out = [
        para(run(title, 46, NAVY, True), before=2200, after=360),
        para(run(info.get("Course", "SYE3104 Software Project Management"), 32, BLUE), after=300),
        para(run(info.get("Institution", "Uganda Christian University"), 26, GREY), after=0),
        para(run("Prepared by", 26, GREY, True), before=3600, after=40),
        para(run(info.get("Prepared by", ""), 26, GREY), after=300),
        para(run("Project period: " + info.get("Project period", ""), 21, GREY), after=60),
        para(run("Report date: " + info.get("Report date", ""), 21, GREY), after=60),
        para(run("Baseline: " + info.get("Baseline", ""), 21, GREY), after=0),
        para(run("Prepared for submission", 18, GREY), before=1800, after=0),
    ]
    return doc[: m.start(2)] + "\n    " + "\n    ".join(out) + "\n    " + doc[m.end(2):]


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def restyle_styles(s):
    def sub(pattern, repl, text, flags=re.S):
        new, n = re.subn(pattern, repl, text, count=1, flags=flags)
        if n == 0:
            print(f"WARNING: style pattern not found: {pattern[:50]}", file=sys.stderr)
        return new

    def edit_style(text, style_id, fn):
        m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % style_id, text, re.S)
        if not m:
            print(f"WARNING: style {style_id} not found", file=sys.stderr)
            return text
        return text[: m.start()] + fn(m.group(0)) + text[m.end():]

    s = sub(r'<w:sz w:val="24" />\s*<w:szCs w:val="24" />',
            f'<w:sz w:val="{BODY_SZ}" /><w:szCs w:val="{BODY_SZ}" />', s)
    s = edit_style(s, "Normal", lambda t: t.replace('<w:sz w:val="24" />', f'<w:sz w:val="{BODY_SZ}" />')
                   .replace('w:after="140" w:line="300"', 'w:after="100" w:line="276"'))
    s = edit_style(s, "BodyText", lambda t: t.replace('<w:sz w:val="24" />', f'<w:sz w:val="{BODY_SZ}" />')
                   .replace('w:after="140" w:before="180" w:line="300"', 'w:after="100" w:before="60" w:line="276"'))
    s = edit_style(s, "Compact", lambda t: t.replace('w:after="36" w:before="36"', 'w:after="20" w:before="20"'))
    s = edit_style(s, "Heading1", lambda t: re.sub(r'<w:sz w:val="\d+" />', '<w:sz w:val="28" />', t)
                   .replace('w:before="360"', 'w:before="280"'))
    s = edit_style(s, "Heading2", lambda t: re.sub(r'<w:sz w:val="\d+" />', '<w:sz w:val="25" />', t)
                   .replace('w:before="160"', 'w:before="200"'))
    s = edit_style(s, "Heading3", lambda t: re.sub(r'<w:sz w:val="\d+" />', '<w:sz w:val="22" />', t))
    s = edit_style(s, "VerbatimChar", lambda t: t.replace('<w:sz w:val="22" />', '<w:sz w:val="19" />'))
    return s


def main(src, dst):
    zin = zipfile.ZipFile(src)
    files = {n: zin.read(n) for n in zin.namelist() if not n.endswith("/")}
    order = [n for n in zin.namelist() if not n.endswith("/")]

    doc = files["word/document.xml"].decode("utf-8")

    # 1. tables
    doc = re.sub(r"<w:tbl>.*?</w:tbl>", lambda m: restyle_table(m.group(0)), doc, flags=re.S)

    # 1b. a stray page break landed on the last contents item (from "\\newpage" in the markdown)
    doc = re.sub(
        r'(<w:pPr><w:pStyle w:val="Compact" /><w:numPr>.*?</w:numPr>)<w:pageBreakBefore />',
        r"\1", doc, flags=re.S,
    )

    # 1c. keep the line introducing a table (e.g. "Milestones.") on the same page as the table
    def keep_intro(m):
        para = m.group(1)
        if "<w:keepNext" not in para:
            para = re.sub(r'(<w:pStyle w:val="[^"]+" />)', r"\1<w:keepNext />", para, count=1)
        return para + m.group(2)

    doc = re.sub(r"(<w:p>(?:(?!<w:p>).)*?</w:p>)(\s*<w:tbl>)", keep_intro, doc, flags=re.S)

    # 2. cover
    doc = rebuild_cover(doc)

    # 3. A4 page and margins (insert before <w:titlePg />)
    pg = (
        f'<w:pgSz w:w="{PAGE_W}" w:h="{PAGE_H}" />'
        f'<w:pgMar w:top="{MARGIN_T}" w:right="{MARGIN_LR}" w:bottom="{MARGIN_B}" w:left="{MARGIN_LR}" '
        f'w:header="567" w:footer="567" w:gutter="0" />'
    )
    doc = re.sub(r"<w:pgSz [^>]*/>|<w:pgMar [^>]*/>", "", doc)
    if "<w:titlePg" in doc:
        doc = doc.replace("<w:titlePg", pg + "<w:titlePg", 1)
    else:
        doc = doc.replace("</w:sectPr>", pg + "</w:sectPr>", 1)

    # body-level 11 pt runs (outside tables and cover) -> body size
    files["word/document.xml"] = doc.encode("utf-8")

    # 4. styles
    files["word/styles.xml"] = restyle_styles(files["word/styles.xml"].decode("utf-8")).encode("utf-8")

    # 5. bigger centred logo on the cover header (keep aspect ratio)
    h = files["word/header-cover.xml"].decode("utf-8")
    h = h.replace('cx="1512000"', 'cx="2160000"').replace('cy="632016"', 'cy="902880"')
    files["word/header-cover.xml"] = h.encode("utf-8")

    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        # [Content_Types].xml first, as Word expects
        for n in order:
            zout.writestr(n, files[n])
    print(f"wrote {dst}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
