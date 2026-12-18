# -*- coding: utf-8 -*-
"""
Generates the master's qualification thesis (kvalifikatsiina robota magistra)
docx file for Ivan Moroz, group IPZm-21, per LNTU's 2026 methodical guidelines
(Metodychni vkazivky do vykonannia kvalifikatsiinoi roboty magistra, 2026)
and DSTU 3008:2015 / DSTU 8302:2015.

Run:  python generate_thesis.py
Output: ../2026 F2 магістр Мороз ІС.docx
"""
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, Cm, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.dirname(HERE)
SCREENSHOTS_DIR = os.path.join(DOCS_DIR, "screenshots")
OUTPUT_PATH = os.path.join(DOCS_DIR, "2026 F2 магістр Мороз ІС.docx")

FONT_NAME = "Times New Roman"
FONT_SIZE = Pt(14)
LINE_SPACING = 1.5

_APOS_RE = re.compile(r"(?<=[А-ЯІЇЄҐа-яіїєґA-Za-z])'(?=[А-ЯІЇЄҐа-яіїєґA-Za-z])")
_INITIALS_AFTER_RE = re.compile(r"([А-ЯІЇЄҐ][а-яіїєґ’']+) +([А-ЯІЇЄҐ]\.) *([А-ЯІЇЄҐ]\.)")
_INITIALS_BEFORE_RE = re.compile(r"([А-ЯІЇЄҐ]\.) +([А-ЯІЇЄҐ]\.) +([А-ЯІЇЄҐ][а-яіїєґ’']+)")
_SINGLE_INIT_AFTER_RE = re.compile(r"(Мартін) +([А-ЯІЇЄҐ]\.)")
_SINGLE_INIT_BEFORE_RE = re.compile(r"([А-ЯІЇЄҐ]\.) +(Бондаренко)")


def normalize_ua(text: str) -> str:
    """
    Normalizes Ukrainian typography per p. 19 of the LNTU guidelines:
    1) Replaces straight ASCII apostrophes inside words with typographical ’ (U+2019).
    2) Inserts non-breaking spaces (U+00A0) between surnames and initials so Word never wraps them across lines.
    """
    if not text:
        return text
    text = _APOS_RE.sub("’", text)
    text = _INITIALS_AFTER_RE.sub("\\1\u00A0\\2\u00A0\\3", text)
    text = _INITIALS_BEFORE_RE.sub("\\1\u00A0\\2\u00A0\\3", text)
    text = _SINGLE_INIT_AFTER_RE.sub("\\1\u00A0\\2", text)
    text = _SINGLE_INIT_BEFORE_RE.sub("\\1\u00A0\\2", text)
    return text


# ----------------------------------------------------------------------------
# Low-level XML helpers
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


def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for side, val in (('top', top), ('bottom', bottom), ('left', left), ('right', right)):
        node = OxmlElement(f'w:{side}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_outline_level(paragraph, level: int):
    """Sets Word outline level (0 for Heading 1, 1 for Heading 2) so Word TOC picks it up while keeping custom formatting."""
    pPr = paragraph._p.get_or_add_pPr()
    outlineLvl = pPr.find(qn('w:outlineLvl'))
    if outlineLvl is None:
        outlineLvl = OxmlElement('w:outlineLvl')
        pPr.append(outlineLvl)
    outlineLvl.set(qn('w:val'), str(level))


def add_field(paragraph, field_code, bold=False, size=Pt(12), default_text=None):
    run_begin = paragraph.add_run()
    run_begin.font.name = FONT_NAME
    run_begin.font.size = size
    if bold:
        run_begin.bold = True
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = field_code
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    run_begin._r.append(fldChar1)
    run_begin._r.append(instrText)
    run_begin._r.append(fldChar2)

    if default_text:
        run_val = paragraph.add_run(default_text)
        run_val.font.name = FONT_NAME
        run_val.font.size = size
        if bold:
            run_val.bold = True

    run_end = paragraph.add_run()
    run_end.font.name = FONT_NAME
    run_end.font.size = size
    if bold:
        run_end.bold = True
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')
    run_end._r.append(fldChar3)
    return run_begin


def _set_run_font(run, font_name, size, bold=False, italic=False, color=None):
    run.font.name = font_name
    run.font.size = size
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), font_name)
    rFonts.set(qn('w:hAnsi'), font_name)
    rFonts.set(qn('w:cs'), font_name)
    rFonts.set(qn('w:eastAsia'), font_name)


def new_paragraph(doc_or_cell, text="", style=None, align=None, first_line_indent=True,
                  bold=False, italic=False, size=None, space_after=0, space_before=0,
                  keep_with_next=False, font_name=FONT_NAME, line_spacing=LINE_SPACING,
                  normalize=True):
    p = doc_or_cell.add_paragraph(style=style)
    pf = p.paragraph_format
    if line_spacing == 1.0:
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    else:
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = line_spacing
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
        out_text = normalize_ua(text) if normalize else text
        lines = out_text.split("\n")
        for idx, line in enumerate(lines):
            run = p.add_run(line)
            _set_run_font(run, font_name, size or FONT_SIZE, bold=bold, italic=italic)
            if idx < len(lines) - 1:
                run.add_break()
    return p


def add_run(paragraph, text, bold=False, italic=False, size=None, font_name=FONT_NAME,
            color=None, normalize=True):
    out_text = normalize_ua(text) if normalize else text
    run = paragraph.add_run(out_text)
    _set_run_font(run, font_name, size or FONT_SIZE, bold=bold, italic=italic, color=color)
    return run


def _is_empty_normal_para(el) -> bool:
    if el.tag != qn('w:p'):
        return False
    if ''.join(el.itertext()).strip() != '':
        return False
    if (el.findall('.//' + qn('w:drawing'))
            or el.findall('.//' + qn('w:br'))
            or el.findall('.//' + qn('w:pBdr'))
            or el.findall('.//' + qn('w:fldChar'))):
        return False
    return True


def ensure_blank_line(doc, keep_with_next=False, line_spacing=LINE_SPACING):
    """Inserts exactly 1 blank line (empty paragraph with 0pt before/after) if the preceding element is not already a blank line."""
    body_el = doc._body._body
    non_sect_children = [el for el in body_el if el.tag != qn('w:sectPr')]
    if non_sect_children and _is_empty_normal_para(non_sect_children[-1]):
        if keep_with_next and doc.paragraphs:
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
        return doc.paragraphs[-1] if doc.paragraphs else None
    return new_paragraph(doc, "", first_line_indent=False, space_before=0, space_after=0,
                         keep_with_next=keep_with_next, line_spacing=line_spacing)


def body_paragraph(doc, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    return new_paragraph(doc, text, align=align, space_before=0, space_after=0)


def heading1(doc, text, page_break_before=True, in_toc=True, blank_after=True):
    """РОЗДІЛ heading — centered, uppercase, bold, no first-line indent, 1 blank line after (per p. 19)."""
    if page_break_before:
        doc.add_page_break()
    # Replace newline with space + line break so TOC shows a space between РОЗДІЛ X and title
    parts = [part.strip().upper() for part in normalize_ua(text).split("\n") if part.strip()]
    p = new_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER,
                      first_line_indent=False, bold=True, space_before=0, space_after=0,
                      keep_with_next=True)
    for idx, part in enumerate(parts):
        prefix = " " if idx > 0 else ""
        r = add_run(p, prefix + part, bold=True, normalize=False)
        if idx < len(parts) - 1:
            r.add_break()
    if in_toc:
        set_outline_level(p, 0)
    if blank_after:
        ensure_blank_line(doc, keep_with_next=True)
    return p


def heading_plain(doc, text, page_break_before=True, in_toc=True, blank_after=True):
    """Structural heading (ВСТУП, ВИСНОВКИ, СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ, etc.)."""
    return heading1(doc, text, page_break_before=page_break_before, in_toc=in_toc, blank_after=blank_after)


def heading2(doc, text):
    """Підрозділ heading — justified, 1.25cm indent, bold, sentence case, 1 blank line before & after (per p. 19)."""
    ensure_blank_line(doc)
    p = new_paragraph(doc, text.rstrip("."), align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                      first_line_indent=True, bold=True, space_before=0, space_after=0,
                      keep_with_next=True)
    set_outline_level(p, 1)
    ensure_blank_line(doc, keep_with_next=True)
    return p


def heading3(doc, text):
    """Пункт / Висновки до розділу heading — 1.25cm indent, bold, sentence case, 1 blank line before & after (per p. 19)."""
    ensure_blank_line(doc)
    p = new_paragraph(doc, text.rstrip("."), align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                      first_line_indent=True, bold=True, space_before=0, space_after=0,
                      keep_with_next=True)
    ensure_blank_line(doc, keep_with_next=True)
    return p


def appendix_heading(doc, letter: str, title: str, page_break_before=True):
    """Formats appendix heading per p. 24 of LNTU 2026 guidelines:
    Centered, bold, sentence case: 'Додаток А' on first line, title in sentence case on next line, 1 blank line after.
    """
    if page_break_before:
        doc.add_page_break()
    p1 = new_paragraph(doc, f"Додаток {letter}", align=WD_ALIGN_PARAGRAPH.CENTER,
                       first_line_indent=False, bold=True, space_before=0, space_after=0, keep_with_next=True)
    set_outline_level(p1, 1)
    p2 = new_paragraph(doc, title.rstrip("."), align=WD_ALIGN_PARAGRAPH.CENTER,
                       first_line_indent=False, bold=True, space_before=0, space_after=0, keep_with_next=True)
    ensure_blank_line(doc, keep_with_next=True)
    return p1, p2


def bullet_list(doc, items, dash=True):
    for item in items:
        p = new_paragraph(doc, "", first_line_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                          space_before=0, space_after=0)
        prefix = "– " if dash else "• "
        add_run(p, prefix + item)


def lettered_list(doc, items):
    """Formats list with Ukrainian lowercase letters a), б), в)... per p. 23 of guidelines."""
    letters = "абвгдежзийклмнопрстуфхцшщюя"
    for idx, item in enumerate(items):
        letter = letters[idx % len(letters)]
        p = new_paragraph(doc, "", first_line_indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
                          space_before=0, space_after=0)
        add_run(p, f"{letter}) {item}")


def formula(doc, expr: str, number: str, explanations=None):
    """Formats a mathematical formula per p. 23-24 of LNTU 2026 guidelines:
    - 1 blank line above and 1 blank line below the formula (p. 23)
    - Centered on the line with right-aligned equation number (X.Y)
    - 'де ...' explanation block starting with paragraph indent and no colon after 'де'.
    """
    ensure_blank_line(doc, keep_with_next=True)
    p = new_paragraph(doc, "", first_line_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT,
                      space_before=0, space_after=0, keep_with_next=True)
    tabs = p.paragraph_format.tab_stops
    tabs.add_tab_stop(Mm(85), WD_TAB_ALIGNMENT.CENTER)
    tabs.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT)
    add_run(p, "\t", normalize=False)
    add_run(p, expr, italic=True, normalize=False)
    add_run(p, f"\t({number})", normalize=False)
    ensure_blank_line(doc, keep_with_next=bool(explanations))

    if explanations:
        for idx, exp in enumerate(explanations):
            if idx == 0:
                body_paragraph(doc, f"де {exp}")
            else:
                body_paragraph(doc, exp)
    return p


def figure(doc, image_path, caption, width_mm=140, source="розроблено автором"):
    """Formats an illustration per p. 20 and Appendix И (p. 42) of LNTU 2026 guidelines:
    - 1 blank line before figure and 1 blank line after figure caption/source.
    """
    ensure_blank_line(doc)
    p_img = new_paragraph(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, first_line_indent=False,
                          space_before=0, space_after=0, keep_with_next=True)
    if image_path and os.path.exists(image_path):
        run = p_img.add_run()
        run.add_picture(image_path, width=Mm(width_mm))
    else:
        run = p_img.add_run(f"[зображення відсутнє: {os.path.basename(image_path or '')}]")
        run.italic = True
    cap = new_paragraph(doc, caption.rstrip("."), align=WD_ALIGN_PARAGRAPH.CENTER,
                        first_line_indent=False, bold=False,
                        space_before=0, space_after=0,
                        keep_with_next=bool(source))
    if source:
        new_paragraph(doc, f"Джерело: {source}", align=WD_ALIGN_PARAGRAPH.CENTER,
                      first_line_indent=False, italic=True, size=Pt(12), space_before=0, space_after=0)
    ensure_blank_line(doc)


def listing(doc, number, title, code_lines):
    """Formats a program code listing per p. 22 of LNTU 2026 guidelines:
    - 1 blank line before 'Лістинг X.Y – ...' and 1 blank line after 'Кінець лістингу X.Y'.
    """
    ensure_blank_line(doc)
    new_paragraph(doc, f"Лістинг {number} – {title.rstrip('.')}", align=WD_ALIGN_PARAGRAPH.CENTER,
                  first_line_indent=False, bold=False, space_before=0, space_after=0,
                  keep_with_next=True)
    _add_horizontal_rule(doc, keep_with_next=True)
    for idx, line in enumerate(code_lines):
        is_last = (idx == len(code_lines) - 1)
        p = new_paragraph(doc, "", first_line_indent=False, space_before=0, space_after=0, line_spacing=1.0,
                          keep_with_next=is_last, normalize=False)
        add_run(p, line if line else " ", font_name="Consolas", size=Pt(12), normalize=False)
    _add_horizontal_rule(doc, keep_with_next=True)
    new_paragraph(doc, f"Кінець лістингу {number}", align=WD_ALIGN_PARAGRAPH.CENTER,
                  first_line_indent=False, size=Pt(14), space_before=0, space_after=0)
    ensure_blank_line(doc)


def _add_horizontal_rule(doc, keep_with_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0)
    if keep_with_next:
        pf.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), '000000')
    pBdr.append(bottom)
    pPr.append(pBdr)


def simple_table(doc, headers, rows, caption=None, number=None, col_aligns=None,
                 font_size=12):
    """Formats a table per p. 21 of LNTU 2026 guidelines:
    - 1 blank line before 'Таблиця X.Y – Назва таблиці'
    - Caption above table, left-aligned with 1.25cm paragraph indent ('Таблиця X.Y – Назва таблиці')
    - Font size 12 pt, single line spacing inside table cells
    - 1 blank line after table (per p. 21).
    """
    if caption and number:
        ensure_blank_line(doc)
        new_paragraph(doc, f"Таблиця {number} – {caption.rstrip('.')}",
                      align=WD_ALIGN_PARAGRAPH.LEFT, first_line_indent=True,
                      space_before=0, space_after=0, keep_with_next=True)
    ncols = len(headers)
    table = doc.add_table(rows=1, cols=ncols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    # Repeat table header on new pages if split
    hdr_trPr = table.rows[0]._tr.get_or_add_trPr()
    hdr_trPr.append(OxmlElement('w:tblHeader'))

    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
        pf.space_before = Pt(2)
        pf.space_after = Pt(2)
        pf.first_line_indent = Cm(0)
        r = p.add_run(normalize_ua(h))
        _set_run_font(r, FONT_NAME, Pt(font_size), bold=True)
        set_cell_border(hdr_cells[i])
        set_cell_margins(hdr_cells[i])

    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            if col_aligns and i < len(col_aligns):
                p.alignment = col_aligns[i]
            else:
                text_val = str(val).strip()
                p.alignment = (
                    WD_ALIGN_PARAGRAPH.CENTER
                    if len(text_val) <= 18 and (text_val.replace(" ", "").isdigit() or i == 0)
                    else WD_ALIGN_PARAGRAPH.LEFT
                )
            pf = p.paragraph_format
            pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
            pf.space_before = Pt(2)
            pf.space_after = Pt(2)
            pf.first_line_indent = Cm(0)
            r = p.add_run(normalize_ua(str(val)))
            _set_run_font(r, FONT_NAME, Pt(font_size), bold=False)
            set_cell_border(cells[i])
            set_cell_margins(cells[i])

    # 1 blank line after table per p. 21
    if caption and number:
        ensure_blank_line(doc)
    else:
        ensure_blank_line(doc, line_spacing=1.0)
    return table


def add_toc_block(doc, toc_entries):
    """Creates a Word TOC field pre-populated with formatted TOC entries (with dot leaders)
    so that the table of contents is immediately visible in any viewer AND updates cleanly via F9 in Word.
    toc_entries: list of (level, title, page_num)
    """
    p_first = new_paragraph(doc, "", first_line_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
    r_begin = p_first.add_run()
    _set_run_font(r_begin, FONT_NAME, FONT_SIZE)
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-2" \\h \\z \\u'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    r_begin._r.append(fldChar1)
    r_begin._r.append(instrText)
    r_begin._r.append(fldChar2)

    for idx, (level, title, page_num) in enumerate(toc_entries):
        p = p_first if idx == 0 else new_paragraph(doc, "", first_line_indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
        pf = p.paragraph_format
        pf.left_indent = Cm(0.75 if level == 2 else 0)
        pf.first_line_indent = Cm(0)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
        add_run(p, normalize_ua(title), bold=(level == 1))
        add_run(p, f"\t{page_num}", bold=False, normalize=False)
        if idx == len(toc_entries) - 1:
            r_end = p.add_run()
            _set_run_font(r_end, FONT_NAME, FONT_SIZE)
            fldChar3 = OxmlElement('w:fldChar')
            fldChar3.set(qn('w:fldCharType'), 'end')
            r_end._r.append(fldChar3)


def set_default_style(doc):
    style = doc.styles['Normal']
    style.font.name = FONT_NAME
    style.font.size = FONT_SIZE
    rpr = style.element.get_or_add_rPr()
    rFonts = rpr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts')
        rpr.append(rFonts)
    rFonts.set(qn('w:ascii'), FONT_NAME)
    rFonts.set(qn('w:hAnsi'), FONT_NAME)
    rFonts.set(qn('w:cs'), FONT_NAME)
    rFonts.set(qn('w:eastAsia'), FONT_NAME)
    pf = style.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = LINE_SPACING
    pf.space_after = Pt(0)
    pf.space_before = Pt(0)


def set_margins(section):
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.left_margin = Mm(30)
    section.right_margin = Mm(10)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.header_distance = Mm(10)
    section.footer_distance = Mm(10)


def add_page_number_header(section):
    """Per p. 20 of LNTU 2026 guidelines:
    Page numbers in top-right corner without period, Times New Roman 12 pt, single line spacing,
    header/footer distance 10 mm, suppressed on title page.
    """
    section.different_first_page_header_footer = True
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(0)
    add_field(p, "PAGE", size=Pt(12), default_text="2")

    fp_header = section.first_page_header
    fp_header.is_linked_to_previous = False
    fp_header.paragraphs[0].text = ""


def enable_update_fields_on_open(doc):
    """Makes Word auto-refresh all fields (TOC, PAGE, etc.) every time the file opens."""
    settings = doc.settings.element
    uf = OxmlElement('w:updateFields')
    uf.set(qn('w:val'), 'true')
    settings.append(uf)


if __name__ == "__main__":
    print("This module only defines helpers; run generate_thesis.py")
