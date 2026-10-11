# -*- coding: utf-8 -*-
"""
Generates the master's qualification thesis (kvalifikatsiina robota magistra)
docx file for Ivan Moroz, group IPZm-11, per LNTU's 2026 methodical guidelines
(Metodychni vkazivky do vykonannia kvalifikatsiinoi roboty magistra).

Run:  python build_thesis.py
Output: ../Мороз ІС (магістр).docx
"""
import copy
import os

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.dirname(HERE)
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
OUTPUT_PATH = os.path.join(DOCS_DIR, "2026 F2 магістр Мороз ІС.docx")

FONT_NAME = "Times New Roman"
FONT_SIZE = Pt(14)
LINE_SPACING = 1.5

# ----------------------------------------------------------------------------
# Low-level helpers
# ----------------------------------------------------------------------------

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_data = kwargs.get(edge, {'sz': 4, 'val': 'single', 'color': '000000'})
        tag = f'w:{edge}'
        element = OxmlElement(tag)
        for key, val in edge_data.items():
            element.set(qn(f'w:{key}'), str(val))
        tcBorders.append(element)
    tcPr.append(tcBorders)


def add_field(paragraph, field_code, bold=False):
    run = paragraph.add_run()
    run.font.name = FONT_NAME
    run.font.size = Pt(12)
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = field_code
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)
    if bold:
        run.bold = True
    return run


def new_paragraph(doc_or_cell, text="", style=None, align=None, first_line_indent=True,
                   bold=False, italic=False, size=None, space_after=0, space_before=0,
                   keep_with_next=False, font_name=FONT_NAME):
    p = doc_or_cell.add_paragraph(style=style)
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = LINE_SPACING
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if first_line_indent:
        pf.first_line_indent = Cm(1.25)
    else:
        pf.first_line_indent = Cm(0)
    if align is not None:
        pf.alignment = align
    if keep_with_next:
        pf.keep_with_next = True
    if text:
        run = p.add_run(text)
        run.font.name = font_name
        run.font.size = size or FONT_SIZE
        run.bold = bold
        run.italic = italic
        rPr = run._r.get_or_add_rPr()
        rFonts = rPr.find(qn('w:rFonts'))
        if rFonts is None:
            rFonts = OxmlElement('w:rFonts')
            rPr.append(rFonts)
        rFonts.set(qn('w:eastAsia'), font_name)
    return p


def add_run(paragraph, text, bold=False, italic=False, size=None, font_name=FONT_NAME,
            color=None):
    run = paragraph.add_run(text)
    run.font.name = font_name
    run.font.size = size or FONT_SIZE
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    return run


def body_paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    return new_paragraph(doc, text, align=align)


def heading1(doc, text, page_break_before=True):
    """РОЗДІЛ heading — centered, uppercase, bold, no first-line indent."""
    if page_break_before:
        doc.add_page_break()
    p = new_paragraph(doc, text.upper(), align=WD_ALIGN_PARAGRAPH.CENTER,
                       first_line_indent=False, bold=True, space_after=6)
    return p


def heading_plain(doc, text, page_break_before=True):
    """Structural heading (ВСТУП, ВИСНОВКИ, etc.) — same styling as heading1."""
    return heading1(doc, text, page_break_before=page_break_before)


def heading2(doc, text):
    """Підрозділ heading — left, abzac indent, bold, sentence case."""
    p = new_paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                       first_line_indent=True, bold=True, space_before=6, space_after=6)
    return p


def bullet_list(doc, items, dash=True):
    for item in items:
        p = new_paragraph(doc, "", first_line_indent=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)
        p.paragraph_format.left_indent = Cm(1.25)
        prefix = "– " if dash else "• "
        add_run(p, prefix + item)
    return


def figure(doc, image_path, caption, width_mm=140, source=None):
    p_img = new_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False,
                           space_before=6)
    if image_path and os.path.exists(image_path):
        run = p_img.add_run()
        run.add_picture(image_path, width=Mm(width_mm))
    else:
        run = p_img.add_run(f"[зображення відсутнє: {os.path.basename(image_path or '')}]")
        run.italic = True
    cap = new_paragraph(doc, caption, align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False,
                         bold=False, space_after=6)
    if source:
        src = new_paragraph(doc, f"Джерело: {source}", align=WD_ALIGN_PARAGRAPH.CENTER,
                             first_line_indent=False, italic=True, size=Pt(12), space_after=6)


def listing(doc, number, title, code_lines):
    cap = new_paragraph(doc, f"Лістинг {number} – {title}", align=WD_ALIGN_PARAGRAPH.CENTER,
                         first_line_indent=False, bold=False, space_before=6)
    # top rule
    _add_horizontal_rule(doc)
    for line in code_lines:
        p = new_paragraph(doc, "", first_line_indent=False, space_after=0)
        p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        run = add_run(p, line if line else " ", font_name="Consolas", size=Pt(12))
    _add_horizontal_rule(doc)
    end = new_paragraph(doc, f"Кінець лістингу {number}", align=WD_ALIGN_PARAGRAPH.CENTER,
                         first_line_indent=False, size=Pt(12), space_after=6)


def _add_horizontal_rule(doc):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'auto')
    pBdr.append(bottom)
    pPr.append(pBdr)


def simple_table(doc, headers, rows, caption=None, number=None, col_widths_mm=None,
                  font_size=12):
    if caption and number:
        new_paragraph(doc, f"Таблиця {number} – {caption}", first_line_indent=False,
                       space_before=6)
    ncols = len(headers)
    table = doc.add_table(rows=1, cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.name = FONT_NAME
        r.font.size = Pt(font_size)
        set_cell_border(hdr_cells[i])
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.name = FONT_NAME
            r.font.size = Pt(font_size)
            set_cell_border(cells[i])
    new_paragraph(doc, "", first_line_indent=False, space_after=6)
    return table


def set_default_style(doc):
    style = doc.styles['Normal']
    style.font.name = FONT_NAME
    style.font.size = FONT_SIZE
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rpr.append(rFonts)
    rFonts.set(qn('w:eastAsia'), FONT_NAME)
    pf = style.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = LINE_SPACING
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)


def set_margins(section):
    section.left_margin = Mm(30)
    section.right_margin = Mm(10)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.header_distance = Mm(10)
    section.footer_distance = Mm(10)


def add_page_number_header(section):
    section.different_first_page_header_footer = True
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    add_field(p, "PAGE")
    # blank first-page header (title page has no visible number)
    fp_header = section.first_page_header
    fp_header.is_linked_to_previous = False
    fp_header.paragraphs[0].text = ""


def enable_update_fields_on_open(doc):
    """Makes Word auto-refresh all fields (TOC, PAGE, etc.) every time the file opens,
    so the ЗМІСТ and page numbers populate without the user manually pressing F9."""
    settings = doc.settings.element
    uf = OxmlElement('w:updateFields')
    uf.set(qn('w:val'), 'true')
    settings.append(uf)


if __name__ == "__main__":
    print("This module only defines helpers; run generate_thesis.py")
