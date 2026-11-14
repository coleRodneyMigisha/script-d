"""Apply the script'd letterhead to a .docx: logo header, footer with page numbers.

Usage: python3 brand/brand_docx.py <in.docx> <out.docx> "<document label>"

- Header: script'd logo (left), course + document label (right), thin rule below.
- Footer: "script'd | SYE3104 Software Project Management" (left), "Page X of Y" (right).
- Renames "Scripted" to "script'd" in body text and title.
Safe to re-run: an existing header/footer added by this script is replaced.
"""
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOGO = HERE / 'header-logo.png'          # 2000 x 836 px
INK = '1B2A4A'
GREY = '5A6478'
EMU_PER_CM = 360000
LOGO_W_CM = 4.2
LOGO_H_CM = LOGO_W_CM * 836 / 2000

R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
NS = (f'xmlns:w="{W_NS}" xmlns:r="{R_NS}" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')


def run(text, size=16, color=GREY, bold=False):
    b = '<w:b/>' if bold else ''
    return (f'<w:r><w:rPr><w:rFonts w:ascii="Inter" w:hAnsi="Inter" w:cs="Inter"/>{b}'
            f'<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr>'
            f'<w:t xml:space="preserve">{text}</w:t></w:r>')


def field(instr, size=16):
    rpr = f'<w:rPr><w:rFonts w:ascii="Inter" w:hAnsi="Inter"/><w:color w:val="{GREY}"/><w:sz w:val="{size}"/></w:rPr>'
    return (f'<w:r>{rpr}<w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r>{rpr}<w:instrText xml:space="preserve"> {instr} </w:instrText></w:r>'
            f'<w:r>{rpr}<w:fldChar w:fldCharType="separate"/></w:r>'
            f'<w:r>{rpr}<w:t>1</w:t></w:r>'
            f'<w:r>{rpr}<w:fldChar w:fldCharType="end"/></w:r>')


def header_xml(label):
    cx, cy = int(LOGO_W_CM * EMU_PER_CM), int(LOGO_H_CM * EMU_PER_CM)
    pic = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
           f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="9001" name="script-d logo" descr="script\'d logo"/>'
           f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic><pic:nvPicPr><pic:cNvPr id="9001" name="header-logo.png"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="rIdBrandLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
           f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
           f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    # One paragraph: logo at left, right tab stop for the label, bottom border as a rule.
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {NS}>'
            f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:pos="10100"/></w:tabs>'
            f'<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="BFD1E6"/></w:pBdr>'
            f'<w:spacing w:after="0"/></w:pPr>{pic}<w:r><w:tab/></w:r>'
            f'{run("SYE3104 Software Project Management", 16, GREY)}'
            f'<w:r><w:br/></w:r><w:r><w:tab/></w:r>{run(label, 18, INK, True)}</w:p></w:hdr>')


def footer_xml():
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {NS}>'
            f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:pos="10100"/></w:tabs>'
            f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="BFD1E6"/></w:pBdr></w:pPr>'
            f'{run("script’d  |  Uganda Christian University, Advent 2026")}<w:r><w:tab/></w:r>'
            f'{run("Page ")}{field("PAGE")}{run(" of ")}{field("NUMPAGES")}</w:p></w:ftr>')


def brand(src, dst, label):
    zin = zipfile.ZipFile(src)
    files = {n: zin.read(n) for n in zin.namelist()}
    zin.close()

    doc = files['word/document.xml'].decode()
    doc = doc.replace('Scripted', 'script’d')
    # Objective 1 was split into its own list (numId 3) by an edit; rejoin the main list.
    doc = doc.replace('<w:numId w:val="3"/>', '<w:numId w:val="1"/>') if doc.count('<w:numId w:val="3"/>') == 1 else doc
    # Header/footer references + room for them in the page margins.
    doc = re.sub(r'<w:headerReference[^>]*/>|<w:footerReference[^>]*/>', '', doc)
    refs = ('<w:headerReference w:type="default" r:id="rIdBrandHdr"/>'
            '<w:footerReference w:type="default" r:id="rIdBrandFtr"/>')
    doc = re.sub(r'<w:sectPr([^>]*)>', lambda m: f'<w:sectPr{m.group(1)}>{refs}', doc)
    doc = re.sub(r'<w:pgMar [^>]*/>',
                 '<w:pgMar w:top="1900" w:right="900" w:bottom="1200" w:left="900" '
                 'w:header="500" w:footer="500" w:gutter="0"/>', doc)
    if 'xmlns:r=' not in doc[:2000]:
        doc = doc.replace('<w:document ', f'<w:document xmlns:r="{R_NS}" ', 1)
    files['word/document.xml'] = doc.encode()

    rels = files['word/_rels/document.xml.rels'].decode()
    rels = re.sub(r'<Relationship Id="rIdBrand[^>]*/>', '', rels)
    rels = rels.replace('</Relationships>',
        f'<Relationship Id="rIdBrandHdr" Type="{R_NS}/header" Target="header-brand.xml"/>'
        f'<Relationship Id="rIdBrandFtr" Type="{R_NS}/footer" Target="footer-brand.xml"/></Relationships>')
    files['word/_rels/document.xml.rels'] = rels.encode()

    files['word/header-brand.xml'] = header_xml(label).encode()
    files['word/footer-brand.xml'] = footer_xml().encode()
    files['word/_rels/header-brand.xml.rels'] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rIdBrandLogo" Type="{R_NS}/image" Target="media/brand-header-logo.png"/>'
        '</Relationships>').encode()
    files['word/media/brand-header-logo.png'] = LOGO.read_bytes()

    ct = files['[Content_Types].xml'].decode()
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default ', '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    for part, typ in (('/word/header-brand.xml', 'header'), ('/word/footer-brand.xml', 'footer')):
        if part not in ct:
            ct = ct.replace('</Types>', f'<Override PartName="{part}" ContentType='
                            f'"application/vnd.openxmlformats-officedocument.wordprocessingml.{typ}+xml"/></Types>')
    files['[Content_Types].xml'] = ct.encode()

    for core in ('docProps/core.xml',):
        if core in files:
            files[core] = files[core].decode().replace('Scripted', 'script’d').encode()

    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zout:
        order = ['[Content_Types].xml'] + [n for n in files if n != '[Content_Types].xml']
        for n in order:
            zout.writestr(n, files[n])


if __name__ == '__main__':
    brand(sys.argv[1], sys.argv[2], sys.argv[3])
