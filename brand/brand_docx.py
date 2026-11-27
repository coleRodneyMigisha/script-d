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



def cover_header_xml():
    """First-page header: centered script'd logo only."""
    cx, cy = int(LOGO_W_CM * EMU_PER_CM), int(LOGO_H_CM * EMU_PER_CM)
    pic = (f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
           f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="9002" name="script-d cover logo" descr="script\'d logo"/>'
           f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
           f'<pic:pic><pic:nvPicPr><pic:cNvPr id="9002" name="header-logo.png"/><pic:cNvPicPr/></pic:nvPicPr>'
           f'<pic:blipFill><a:blip r:embed="rIdBrandLogo"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
           f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
           f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
           f'</a:graphicData></a:graphic></wp:inline></w:drawing></w:r>')
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:hdr {NS}>'
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:after="0"/></w:pPr>{pic}</w:p></w:hdr>')


def footer_xml():
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr {NS}>'
            f'<w:p><w:pPr><w:tabs><w:tab w:val="right" w:pos="10100"/></w:tabs>'
            f'<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="BFD1E6"/></w:pBdr></w:pPr>'
            f'{run("script’d  |  Uganda Christian University, Advent 2026")}<w:r><w:tab/></w:r>'
            f'{run("Page ")}{field("PAGE")}{run(" of ")}{field("NUMPAGES")}</w:p></w:ftr>')




def style_report_parts(files):
    """Set consistent report typography and restrained table formatting."""
    import xml.etree.ElementTree as ET

    ET.register_namespace('w', W_NS)
    ns = {'w': W_NS}
    q = lambda tag: f'{{{W_NS}}}{tag}'

    # Body and heading styles. Word sizes are stored in half-points.
    styles = ET.fromstring(files['word/styles.xml'])
    style_sizes = {
        'Normal': ('24', False, '243047'),
        'BodyText': ('24', False, '243047'),
        'Title': ('36', True, INK),
        'Subtitle': ('22', False, GREY),
        'Heading1': ('32', True, INK),
        'Heading2': ('28', True, INK),
        'Heading3': ('24', True, INK),
    }
    for style in styles.findall('w:style', ns):
        style_id = style.get(q('styleId'))
        if style_id not in style_sizes:
            continue
        size, bold, color = style_sizes[style_id]
        rpr = style.find('w:rPr', ns)
        if rpr is None:
            rpr = ET.SubElement(style, q('rPr'))
        fonts = rpr.find('w:rFonts', ns)
        if fonts is None:
            fonts = ET.SubElement(rpr, q('rFonts'))
        for attr in ('ascii', 'hAnsi', 'cs', 'eastAsia'):
            fonts.set(q(attr), 'Inter')
        sz = rpr.find('w:sz', ns)
        if sz is None:
            sz = ET.SubElement(rpr, q('sz'))
        sz.set(q('val'), size)
        if bold:
            b = rpr.find('w:b', ns)
            if b is None:
                b = ET.SubElement(rpr, q('b'))
        else:
            b = rpr.find('w:b', ns)
            if b is not None:
                rpr.remove(b)
        col = rpr.find('w:color', ns)
        if col is None:
            col = ET.SubElement(rpr, q('color'))
        col.set(q('val'), color)
        if style_id in ('Normal', 'BodyText'):
            ppr = style.find('w:pPr', ns)
            if ppr is None:
                ppr = ET.SubElement(style, q('pPr'))
            spacing = ppr.find('w:spacing', ns)
            if spacing is None:
                spacing = ET.SubElement(ppr, q('spacing'))
            spacing.set(q('after'), '140')
            spacing.set(q('line'), '300')
            spacing.set(q('lineRule'), 'auto')
        elif style_id.startswith('Heading') or style_id == 'Title':
            ppr = style.find('w:pPr', ns)
            if ppr is None:
                ppr = ET.SubElement(style, q('pPr'))
            keep = ppr.find('w:keepNext', ns)
            if keep is None:
                ET.SubElement(ppr, q('keepNext'))

    files['word/styles.xml'] = ET.tostring(styles, encoding='utf-8', xml_declaration=True)

    # Table borders, cell padding, header band and alternating body rows.
    document = ET.fromstring(files['word/document.xml'])

    # Start the contents, report body and appendices on deliberate new pages.
    page_break_headings = {
        'Table of Contents',
        'Report sections 1–5: introduction and parts (a)–(d)',
        'Appendices and supporting evidence',
    }

    # Keep cover-page text out of the generated table of contents while styling it.
    for paragraph in document.findall('.//w:p', ns):
        paragraph_text = ''.join(node.text or '' for node in paragraph.findall('.//w:t', ns)).strip()

        if paragraph_text in page_break_headings:
            ppr = paragraph.find('w:pPr', ns)
            if ppr is None:
                ppr = ET.Element(q('pPr'))
                paragraph.insert(0, ppr)
            if ppr.find('w:pageBreakBefore', ns) is None:
                ET.SubElement(ppr, q('pageBreakBefore'))

        cover_style = None
        if paragraph_text in ("script'd", "script’d"):
            cover_style = ('40', True, INK)
        elif paragraph_text == 'Software Project Management Report':
            cover_style = ('30', True, INK)
        elif paragraph_text.startswith(('Course:', 'Institution:', 'Prepared by:',
                                         'Project period:', 'Report date:', 'Baseline:')):
            cover_style = ('22', False, GREY)
        elif paragraph_text.startswith('Submission status:'):
            cover_style = ('20', False, GREY)
        if cover_style:
            size, bold, color = cover_style
            ppr = paragraph.find('w:pPr', ns)
            if ppr is None:
                ppr = ET.Element(q('pPr'))
                paragraph.insert(0, ppr)
            align = ppr.find('w:jc', ns)
            if align is None:
                align = ET.SubElement(ppr, q('jc'))
            align.set(q('val'), 'center')
            for run in paragraph.findall('.//w:r', ns):
                rpr = run.find('w:rPr', ns)
                if rpr is None:
                    rpr = ET.Element(q('rPr'))
                    run.insert(0, rpr)
                fonts = rpr.find('w:rFonts', ns)
                if fonts is None:
                    fonts = ET.SubElement(rpr, q('rFonts'))
                fonts.set(q('ascii'), 'Inter')
                fonts.set(q('hAnsi'), 'Inter')
                run_size = rpr.find('w:sz', ns)
                if run_size is None:
                    run_size = ET.SubElement(rpr, q('sz'))
                run_size.set(q('val'), size)
                run_color = rpr.find('w:color', ns)
                if run_color is None:
                    run_color = ET.SubElement(rpr, q('color'))
                run_color.set(q('val'), color)
                if bold and rpr.find('w:b', ns) is None:
                    ET.SubElement(rpr, q('b'))

    for table in document.findall('.//w:tbl', ns):
        tblpr = table.find('w:tblPr', ns)
        if tblpr is None:
            tblpr = ET.Element(q('tblPr'))
            table.insert(0, tblpr)

        borders = tblpr.find('w:tblBorders', ns)
        if borders is None:
            borders = ET.SubElement(tblpr, q('tblBorders'))
        for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
            node = borders.find(f'w:{edge}', ns)
            if node is None:
                node = ET.SubElement(borders, q(edge))
            node.set(q('val'), 'single')
            node.set(q('sz'), '4')
            node.set(q('space'), '0')
            node.set(q('color'), 'D7DFEA')

        margins = tblpr.find('w:tblCellMar', ns)
        if margins is None:
            margins = ET.SubElement(tblpr, q('tblCellMar'))
        for side, value in (('top', '90'), ('bottom', '90'), ('start', '110'), ('end', '110')):
            node = margins.find(f'w:{side}', ns)
            if node is None:
                node = ET.SubElement(margins, q(side))
            node.set(q('w'), value)
            node.set(q('type'), 'dxa')

        rows = table.findall('w:tr', ns)
        for row_index, row in enumerate(rows):
            trpr = row.find('w:trPr', ns)
            if trpr is None:
                trpr = ET.Element(q('trPr'))
                row.insert(0, trpr)
            if trpr.find('w:cantSplit', ns) is None:
                ET.SubElement(trpr, q('cantSplit'))
            if row_index == 0 and trpr.find('w:tblHeader', ns) is None:
                ET.SubElement(trpr, q('tblHeader'))

            for cell in row.findall('w:tc', ns):
                tcpr = cell.find('w:tcPr', ns)
                if tcpr is None:
                    tcpr = ET.Element(q('tcPr'))
                    cell.insert(0, tcpr)
                valign = tcpr.find('w:vAlign', ns)
                if valign is None:
                    valign = ET.SubElement(tcpr, q('vAlign'))
                valign.set(q('val'), 'center')

                shade = None
                if row_index == 0:
                    shade = '1B2A4A'
                elif row_index % 2 == 0:
                    shade = 'F3F6FA'
                if shade:
                    shd = tcpr.find('w:shd', ns)
                    if shd is None:
                        shd = ET.SubElement(tcpr, q('shd'))
                    shd.set(q('fill'), shade)
                    shd.set(q('val'), 'clear')

                for run in cell.findall('.//w:r', ns):
                    rpr = run.find('w:rPr', ns)
                    if rpr is None:
                        rpr = ET.Element(q('rPr'))
                        run.insert(0, rpr)
                    fonts = rpr.find('w:rFonts', ns)
                    if fonts is None:
                        fonts = ET.SubElement(rpr, q('rFonts'))
                    fonts.set(q('ascii'), 'Inter')
                    fonts.set(q('hAnsi'), 'Inter')
                    size = rpr.find('w:sz', ns)
                    if size is None:
                        size = ET.SubElement(rpr, q('sz'))
                    size.set(q('val'), '21')  # 10.5 pt tables remain readable without crowding.
                    if row_index == 0:
                        bold = rpr.find('w:b', ns)
                        if bold is None:
                            ET.SubElement(rpr, q('b'))
                        color = rpr.find('w:color', ns)
                        if color is None:
                            color = ET.SubElement(rpr, q('color'))
                        color.set(q('val'), 'FFFFFF')
                    elif rpr.find('w:color', ns) is None:
                        color = ET.SubElement(rpr, q('color'))
                        color.set(q('val'), '243047')

    files['word/document.xml'] = ET.tostring(document, encoding='utf-8', xml_declaration=True)

    if 'word/settings.xml' in files:
        settings = ET.fromstring(files['word/settings.xml'])
        update = settings.find('w:updateFields', ns)
        if update is None:
            update = ET.SubElement(settings, q('updateFields'))
        update.set(q('val'), 'true')
        files['word/settings.xml'] = ET.tostring(settings, encoding='utf-8', xml_declaration=True)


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
    refs = ('<w:headerReference w:type="first" r:id="rIdBrandCoverHdr"/>'
            '<w:headerReference w:type="default" r:id="rIdBrandHdr"/>'
            '<w:footerReference w:type="default" r:id="rIdBrandFtr"/>')
    doc = re.sub(r'<w:sectPr([^>]*)>', lambda m: f'<w:sectPr{m.group(1)}>{refs}', doc)
    if '<w:docGrid' in doc:
        doc = doc.replace('<w:docGrid', '<w:titlePg/><w:docGrid', 1)
    else:
        doc = doc.replace('</w:sectPr>', '<w:titlePg/></w:sectPr>')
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
        f'<Relationship Id="rIdBrandCoverHdr" Type="{R_NS}/header" Target="header-cover.xml"/>'
        f'<Relationship Id="rIdBrandFtr" Type="{R_NS}/footer" Target="footer-brand.xml"/></Relationships>')
    files['word/_rels/document.xml.rels'] = rels.encode()

    files['word/header-brand.xml'] = header_xml(label).encode()
    files['word/header-cover.xml'] = cover_header_xml().encode()
    files['word/footer-brand.xml'] = footer_xml().encode()
    files['word/_rels/header-cover.xml.rels'] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rIdBrandLogo" Type="{R_NS}/image" Target="media/brand-header-logo.png"/>'
        '</Relationships>').encode()
    files['word/_rels/header-brand.xml.rels'] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rIdBrandLogo" Type="{R_NS}/image" Target="media/brand-header-logo.png"/>'
        '</Relationships>').encode()
    files['word/media/brand-header-logo.png'] = LOGO.read_bytes()

    style_report_parts(files)

    ct = files['[Content_Types].xml'].decode()
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default ', '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    for part, typ in (('/word/header-brand.xml', 'header'), ('/word/header-cover.xml', 'header'), ('/word/footer-brand.xml', 'footer')):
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
