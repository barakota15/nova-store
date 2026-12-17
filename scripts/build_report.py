#!/usr/bin/env python3
"""
Build Nova Store Final Digital Marketing Project Report (.docx -> .pdf).
Executive Tech-Magazine Design | 100% Native Arabic RTL | Zero Grades | Zero Blank Pages.
"""
import os
import re
from PIL import Image
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE = "/Users/barakota15/Documents/nova-store"
OUT_DOCX = os.path.join(BASE, "output", "Nova_Store_Final_Project.docx")
SITE_DIR = os.path.join(BASE, "screenshots", "site")
STEP_DIR = os.path.join(BASE, "screenshots", "steps")
LOGO_PNG = os.path.join(BASE, "brand_assets", "logo.png")

FONT = "IBM Plex Sans Arabic"

# Brand Colors
C_BLUE   = RGBColor(0x1D, 0x4E, 0xD8)  # #1D4ED8 Royal Electric Blue
C_ORANGE = RGBColor(0xF9, 0x73, 0x16)  # #F97316 Sunset Orange
C_NAVY   = RGBColor(0x0F, 0x17, 0x2A)  # #0F172A Deep Midnight Navy
C_TEXT   = RGBColor(0x1E, 0x29, 0x3B)  # #1E293B Dark Slate Body
C_MUTED  = RGBColor(0x47, 0x55, 0x69)  # #475569 Muted Slate
C_WHITE  = RGBColor(0xFF, 0xFF, 0xFF)

HEX_BLUE     = "1D4ED8"
HEX_ORANGE   = "F97316"
HEX_NAVY     = "0F172A"
HEX_ICE_GRAY = "F8FAFC"
HEX_ICE_BLUE = "EFF6FF"
HEX_ORANGE_LT= "FFF7ED"
HEX_WHITE    = "FFFFFF"
HEX_BORDER   = "CBD5E1"
HEX_DARK_BDR = "1E293B"

# Regex to split LTR tokens (English phrases, hex codes, emails, URLs, copyright, IDs)
LTR_RE = re.compile(
    r"(©\s*\d{4}\s+Nova Store\. All Rights Reserved\."
    r"|#[0-9A-Fa-f]{6}"
    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    r"|/[a-z0-9/_-]+/"
    r"|ID\s+\d+"
    r"|[A-Za-z][A-Za-z0-9 &/+._-]*[A-Za-z0-9])"
)


def set_para_rtl(p):
    pPr = p._p.get_or_add_pPr()
    bidi = pPr.find(qn("w:bidi"))
    if bidi is None:
        bidi = OxmlElement("w:bidi")
        pPr.append(bidi)
    bidi.set(qn("w:val"), "1")


def set_run_font(r, size_pt=10.5, bold=False, italic=False, color=C_TEXT, rtl=True):
    r.font.name = FONT
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    if color is not None:
        r.font.color.rgb = color
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rFonts.set(qn(attr), FONT)
    # Match complex-script size and bold so Arabic renders identically in Word & LibreOffice
    for tag, val in (("w:sz", str(int(size_pt * 2))), ("w:szCs", str(int(size_pt * 2)))):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set(qn("w:val"), val)
    if bold:
        if rPr.find(qn("w:bCs")) is None:
            rPr.append(OxmlElement("w:bCs"))
    rtl_el = rPr.find(qn("w:rtl"))
    if rtl_el is None:
        rtl_el = OxmlElement("w:rtl")
        rPr.append(rtl_el)
    rtl_el.set(qn("w:val"), "1" if rtl else "0")


def add_mixed_runs(p, text, size_pt=10.5, bold=False, italic=False, color=C_TEXT, force_ltr=False):
    """Add text with automatic BiDi isolation for English terms, hex codes, emails, and copyright."""
    if force_ltr:
        r = p.add_run("\u200e" + text + "\u200e")
        set_run_font(r, size_pt=size_pt, bold=bold, italic=italic, color=color, rtl=False)
        return
    pos = 0
    for m in LTR_RE.finditer(text):
        if m.start() > pos:
            seg = text[pos:m.start()]
            r = p.add_run(seg)
            set_run_font(r, size_pt=size_pt, bold=bold, italic=italic, color=color, rtl=True)
        tok = m.group(0)
        r = p.add_run("\u200e" + tok + "\u200e")
        set_run_font(r, size_pt=size_pt, bold=bold, italic=italic, color=color, rtl=False)
        pos = m.end()
    if pos < len(text):
        r = p.add_run(text[pos:])
        set_run_font(r, size_pt=size_pt, bold=bold, italic=italic, color=color, rtl=True)


def add_p(container, text="", size_pt=10.5, bold=False, italic=False, color=C_TEXT,
          align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=0, space_after=5, line_spacing=1.32,
          keep_with_next=False, force_ltr=False):
    p = container.add_paragraph()
    set_para_rtl(p)
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    pf.keep_with_next = keep_with_next
    if text:
        add_mixed_runs(p, text, size_pt=size_pt, bold=bold, italic=italic, color=color, force_ltr=force_ltr)
    return p


def add_bullet(container, lead, body="", size_pt=10.2, space_after=3.5):
    p = container.add_paragraph()
    set_para_rtl(p)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.3
    pf.right_indent = Cm(0.45)
    pf.first_line_indent = Cm(-0.32)
    r_dot = p.add_run("▪  ")
    set_run_font(r_dot, size_pt=size_pt, bold=True, color=C_ORANGE, rtl=True)
    if body:
        add_mixed_runs(p, lead + " ", size_pt=size_pt, bold=True, color=C_NAVY)
        add_mixed_runs(p, body, size_pt=size_pt, bold=False, color=C_TEXT)
    else:
        add_mixed_runs(p, lead, size_pt=size_pt, bold=False, color=C_TEXT)
    return p


def set_table_rtl(tbl):
    tblPr = tbl._tbl.tblPr
    if tblPr.find(qn("w:bidiVisual")) is None:
        tblPr.append(OxmlElement("w:bidiVisual"))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        if spec is None:
            continue
        el = tcBorders.find(qn(f"w:{side}"))
        if el is not None:
            tcBorders.remove(el)
        el = OxmlElement(f"w:{side}")
        val, sz, color = spec
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        tcBorders.append(el)


def set_table_borders(tbl, color=HEX_BORDER, sz=4, outer_color=HEX_BLUE, outer_sz=6):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{outer_color}"/>'
        f'<w:bottom w:val="single" w:sz="{outer_sz}" w:space="0" w:color="{outer_color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_col_widths(tbl, widths_in):
    tbl.autofit = False
    tblGrid = tbl._tbl.tblGrid
    if tblGrid is not None:
        tbl._tbl.remove(tblGrid)
    tblGrid = OxmlElement("w:tblGrid")
    for w in widths_in:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(w * 1440)))
        tblGrid.append(gc)
    tbl._tbl.insert(1, tblGrid)
    for row in tbl.rows:
        for idx, w in enumerate(widths_in):
            tcPr = row.cells[idx]._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.append(tcW)
            tcW.set(qn("w:w"), str(int(w * 1440)))
            tcW.set(qn("w:type"), "dxa")


def add_section_header(doc, num, title, subtitle="", page_break=True):
    """Numbered Orange pill/badge (01..07) + bold Midnight Navy title + Electric Blue underline."""
    if page_break:
        doc.add_page_break()
    tbl = doc.add_table(rows=1, cols=2)
    set_table_rtl(tbl)
    tbl.autofit = False
    # Widths: 0.65 in orange badge + 6.25 in title = 6.90 in total
    set_col_widths(tbl, [0.68, 6.22])
    set_row_cant_split(tbl.rows[0])

    c_num = tbl.cell(0, 0)
    c_ttl = tbl.cell(0, 1)
    c_num.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c_ttl.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    set_cell_shading(c_num, HEX_ORANGE)
    set_cell_shading(c_ttl, HEX_WHITE)
    set_cell_margins(c_num, top=90, bottom=90, left=80, right=80)
    set_cell_margins(c_ttl, top=70, bottom=70, left=100, right=160)
    none_b = ("none", 0, "auto")
    blue_b = ("single", 18, HEX_BLUE)
    set_cell_borders(c_num, top=none_b, bottom=blue_b, left=none_b, right=none_b)
    set_cell_borders(c_ttl, top=none_b, bottom=blue_b, left=none_b, right=none_b)

    p0 = c_num.paragraphs[0]
    set_para_rtl(p0)
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    p0.paragraph_format.keep_with_next = True
    add_mixed_runs(p0, num, size_pt=15, bold=True, color=C_WHITE, force_ltr=True)

    p1 = c_ttl.paragraphs[0]
    set_para_rtl(p1)
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(2 if subtitle else 0)
    p1.paragraph_format.keep_with_next = True
    add_mixed_runs(p1, title, size_pt=14.5, bold=True, color=C_NAVY)
    if subtitle:
        p2 = add_p(c_ttl, subtitle, size_pt=9.2, color=C_MUTED, space_before=0, space_after=0, keep_with_next=True)

    # Small spacer
    sp = add_p(doc, "", size_pt=4, space_before=0, space_after=4, keep_with_next=True)


def add_subhead(doc, text):
    p = add_p(doc, "", size_pt=11.8, bold=True, color=C_BLUE, space_before=8, space_after=4, keep_with_next=True)
    r_bar = p.add_run("▌ ")
    set_run_font(r_bar, size_pt=11.5, bold=True, color=C_ORANGE, rtl=True)
    add_mixed_runs(p, text, size_pt=11.8, bold=True, color=C_BLUE)
    return p


def add_callout(doc, title, body, border_hex=HEX_ORANGE, bg_hex=HEX_ICE_BLUE, add_spacer=True):
    tbl = doc.add_table(rows=1, cols=1)
    set_table_rtl(tbl)
    set_col_widths(tbl, [6.90])
    set_row_cant_split(tbl.rows[0])
    c = tbl.cell(0, 0)
    set_cell_shading(c, bg_hex)
    set_cell_margins(c, top=75, bottom=75, left=140, right=160)
    none_b = ("none", 0, "auto")
    set_cell_borders(c, top=("single", 4, HEX_BORDER), bottom=("single", 4, HEX_BORDER),
                     left=("single", 4, HEX_BORDER), right=("single", 24, border_hex))
    p = c.paragraphs[0]
    set_para_rtl(p)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2 if body else 0)
    p.paragraph_format.line_spacing = 1.25
    add_mixed_runs(p, title, size_pt=10.0, bold=True, color=C_NAVY)
    if body:
        add_p(c, body, size_pt=9.2, color=C_TEXT, space_before=0, space_after=0, line_spacing=1.25)
    if add_spacer:
        add_p(doc, "", size_pt=2, space_before=0, space_after=2)


def add_styled_table(doc, headers, rows, widths, total_row_indices=None, highlight_col=None, font_size=9.5, pad_v=80, space_after=4):
    total_row_indices = set(total_row_indices or [])
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    set_table_rtl(tbl)
    set_table_borders(tbl)
    set_col_widths(tbl, widths)

    # Header row
    hdr = tbl.rows[0]
    set_row_header(hdr)
    set_row_cant_split(hdr)
    for j, h in enumerate(headers):
        cell = hdr.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_BLUE)
        set_cell_margins(cell, top=pad_v + 10, bottom=pad_v + 10, left=105, right=105)
        p = cell.paragraphs[0]
        set_para_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_mixed_runs(p, h, size_pt=font_size, bold=True, color=C_WHITE)

    # Body rows
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        is_total = i in total_row_indices
        bg = HEX_ORANGE if is_total else (HEX_ICE_BLUE if i % 2 == 1 else HEX_WHITE)
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            cell_bg = bg
            if not is_total and highlight_col is not None and j == highlight_col:
                cell_bg = HEX_ORANGE_LT
            set_cell_shading(cell, cell_bg)
            set_cell_margins(cell, top=pad_v, bottom=pad_v, left=100, right=100)
            p = cell.paragraphs[0]
            set_para_rtl(p)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.22
            txt_color = C_WHITE if is_total else (C_BLUE if (highlight_col == j) else (C_NAVY if j == 0 else C_TEXT))
            is_bold = is_total or (j == 0) or (highlight_col == j)
            add_mixed_runs(p, val, size_pt=font_size, bold=is_bold, color=txt_color)

    if space_after > 0:
        add_p(doc, "", size_pt=2, space_before=0, space_after=space_after)
    return tbl


def add_figure(doc, img_path, fig_title, caption, max_w=6.55, max_h=4.35, page_break_before=False, add_spacer=True):
    if page_break_before:
        doc.add_page_break()
    with Image.open(img_path) as im:
        w_px, h_px = im.size
    aspect = h_px / w_px
    w_in = max_w
    h_in = w_in * aspect
    if h_in > max_h:
        h_in = max_h
        w_in = h_in / aspect

    tbl = doc.add_table(rows=2, cols=1)
    set_table_rtl(tbl)
    set_col_widths(tbl, [6.90])
    set_row_cant_split(tbl.rows[0])
    set_row_cant_split(tbl.rows[1])

    # Image cell
    c_img = tbl.cell(0, 0)
    set_cell_shading(c_img, HEX_ICE_GRAY)
    set_cell_margins(c_img, top=65, bottom=65, left=70, right=70)
    set_cell_borders(c_img,
                     top=("single", 8, HEX_BLUE), bottom=("none", 0, "auto"),
                     left=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER))
    p_img = c_img.paragraphs[0]
    set_para_rtl(p_img)
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(0)
    p_img.paragraph_format.space_after = Pt(0)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(w_in))

    # Caption cell
    c_cap = tbl.cell(1, 0)
    set_cell_shading(c_cap, HEX_WHITE)
    set_cell_margins(c_cap, top=65, bottom=70, left=120, right=130)
    set_cell_borders(c_cap,
                     top=("single", 6, HEX_ORANGE), bottom=("single", 6, HEX_BORDER),
                     left=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER))
    p_t = c_cap.paragraphs[0]
    set_para_rtl(p_t)
    p_t.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_t.paragraph_format.space_before = Pt(0)
    p_t.paragraph_format.space_after = Pt(2)
    add_mixed_runs(p_t, fig_title, size_pt=10.0, bold=True, color=C_NAVY)
    add_p(c_cap, caption, size_pt=9.0, color=C_MUTED, space_before=0, space_after=0, line_spacing=1.22)

    if add_spacer:
        add_p(doc, "", size_pt=2, space_before=0, space_after=4)


def add_page_number_field(p):
    r1 = p.add_run("صفحة ")
    set_run_font(r1, size_pt=8.5, color=C_MUTED, rtl=True)
    r = p.add_run()
    set_run_font(r, size_pt=8.5, bold=True, color=C_BLUE, rtl=False)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    r._r.append(fld1)
    r._r.append(instr)
    r._r.append(fld2)
    r._r.append(fld3)


def build():
    doc = Document()

    # Page setup: A4 with balanced executive margins
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.68)
    sec.bottom_margin = Inches(0.68)
    sec.left_margin = Inches(0.68)
    sec.right_margin = Inches(0.68)
    sec.different_first_page_header_footer = True

    # Default Normal style RTL + IBM Plex Sans Arabic
    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = C_TEXT

    # Running Header & Footer (content pages)
    hdr_tbl = sec.header.add_table(rows=1, cols=1, width=Inches(6.90))
    set_table_rtl(hdr_tbl)
    set_col_widths(hdr_tbl, [6.90])
    none_b = ("none", 0, "auto")
    thin_b = ("single", 6, HEX_BLUE)
    c_hdr = hdr_tbl.cell(0, 0)
    set_cell_margins(c_hdr, top=20, bottom=50, left=0, right=0)
    set_cell_borders(c_hdr, top=none_b, bottom=thin_b, left=none_b, right=none_b)
    ph = c_hdr.paragraphs[0]
    set_para_rtl(ph)
    ph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_mixed_runs(ph, "تقرير المشروع النهائي للتسويق الرقمي — Nova Store", size_pt=8.5, bold=True, color=C_NAVY)
    add_mixed_runs(ph, "   |   ", size_pt=8.5, bold=True, color=C_ORANGE)
    add_mixed_runs(ph, "Smart Technology for Less", size_pt=8.5, bold=True, color=C_ORANGE, force_ltr=True)

    ftr_tbl = sec.footer.add_table(rows=1, cols=2, width=Inches(6.90))
    set_table_rtl(ftr_tbl)
    set_col_widths(ftr_tbl, [3.80, 3.10])
    top_b = ("single", 6, HEX_ORANGE)
    for c in ftr_tbl.rows[0].cells:
        set_cell_margins(c, top=50, bottom=20, left=0, right=0)
        set_cell_borders(c, top=top_b, bottom=none_b, left=none_b, right=none_b)
    pf_r = ftr_tbl.cell(0, 0).paragraphs[0]
    set_para_rtl(pf_r)
    pf_r.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    add_mixed_runs(pf_r, "© 2026 Nova Store. All Rights Reserved.", size_pt=8.5, color=C_MUTED, force_ltr=True)
    pf_l = ftr_tbl.cell(0, 1).paragraphs[0]
    set_para_rtl(pf_l)
    pf_l.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_page_number_field(pf_l)

    # =========================================================================
    # COVER PAGE — Modern Tech-Magazine Cover (NO executive summary box!)
    # =========================================================================
    top_bar = doc.add_table(rows=1, cols=2)
    set_table_rtl(top_bar)
    set_col_widths(top_bar, [3.60, 3.30])
    set_row_cant_split(top_bar.rows[0])
    for idx, txt in enumerate(("تقرير المشروع النهائي | التسويق الرقمي", "NOVA STORE — EGYPT TECH E-COMMERCE")):
        c = top_bar.cell(0, idx)
        set_cell_shading(c, HEX_NAVY)
        set_cell_margins(c, top=140, bottom=140, left=160, right=160)
        set_cell_borders(c, top=none_b, bottom=("single", 24, HEX_ORANGE), left=none_b, right=none_b)
        p = c.paragraphs[0]
        set_para_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if idx == 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        add_mixed_runs(p, txt, size_pt=9.5, bold=True, color=C_WHITE if idx == 0 else C_ORANGE, force_ltr=(idx == 1))

    add_p(doc, "", size_pt=14, space_before=10, space_after=8)

    # Centered Nova Store N-spark logo
    p_logo = add_p(doc, "", align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=10)
    p_logo.add_run().add_picture(LOGO_PNG, width=Inches(1.65))

    # Main Electric Blue Title & Orange Subtitle
    add_p(doc, "المشروع النهائي لمادة التسويق الرقمي", size_pt=14, bold=True, color=C_MUTED,
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=4)
    add_p(doc, "متجر Nova Store", size_pt=28, bold=True, color=C_BLUE,
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=6)
    add_p(doc, "Smart Technology for Less", size_pt=16, bold=True, color=C_ORANGE,
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=4, force_ltr=True)
    add_p(doc, "تكنولوجيا ذكية بسعر أقل — متجر إلكتروني مصري للإكسسوارات والتقنية اليومية",
          size_pt=11.5, color=C_NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=16)

    # Subtle divider line
    div = doc.add_table(rows=1, cols=1)
    set_table_rtl(div)
    set_col_widths(div, [2.6])
    c_div = div.cell(0, 0)
    set_cell_margins(c_div, top=0, bottom=0, left=0, right=0)
    set_cell_borders(c_div, top=("single", 12, HEX_ORANGE), bottom=none_b, left=none_b, right=none_b)
    add_p(doc, "", size_pt=8, space_before=6, space_after=6)

    # Team Roster Heading
    add_p(doc, "أعضاء فريق العمل (Project Team)", size_pt=12.5, bold=True, color=C_NAVY,
          align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=8)

    team_rows = [
        ["Abdelrahman Yasser — ID 32410257", "Ahmed Othman — ID 32410081"],
        ["Ahmed Yahya — ID 32410057",        "Amira Nasser — ID 32410101"],
        ["Falak Mohammed — ID 32410176",     "Mariem Mohamed — ID 32420001"],
        ["Rawda Khaled — ID 32410100",       "العام الأكاديمي: 2026"],
    ]
    t_tbl = doc.add_table(rows=1 + len(team_rows), cols=2)
    set_table_rtl(t_tbl)
    set_table_borders(t_tbl, color=HEX_BORDER, sz=4, outer_color=HEX_BLUE, outer_sz=8)
    set_col_widths(t_tbl, [3.45, 3.45])
    # Header
    set_row_cant_split(t_tbl.rows[0])
    for j, htxt in enumerate(("الاسم والرقم الجامعي", "الاسم والرقم الجامعي")):
        c = t_tbl.cell(0, j)
        set_cell_shading(c, HEX_BLUE)
        set_cell_margins(c, top=90, bottom=90, left=130, right=130)
        p = c.paragraphs[0]
        set_para_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_mixed_runs(p, htxt, size_pt=10, bold=True, color=C_WHITE)
    for i, rdata in enumerate(team_rows):
        row = t_tbl.rows[i + 1]
        set_row_cant_split(row)
        bg = HEX_ICE_BLUE if i % 2 == 1 else HEX_WHITE
        for j, val in enumerate(rdata):
            c = row.cells[j]
            set_cell_shading(c, HEX_ORANGE_LT if (i == 3 and j == 1) else bg)
            set_cell_margins(c, top=95, bottom=95, left=130, right=130)
            p = c.paragraphs[0]
            set_para_rtl(p)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            is_ar_meta = (i == 3 and j == 1)
            add_mixed_runs(p, val, size_pt=10.2, bold=True,
                           color=C_ORANGE if is_ar_meta else C_NAVY, force_ltr=not is_ar_meta)

    add_p(doc, "", size_pt=12, space_before=12, space_after=8)

    # Metadata strip at bottom of cover (compact, no executive summary)
    meta_tbl = doc.add_table(rows=1, cols=3)
    set_table_rtl(meta_tbl)
    set_col_widths(meta_tbl, [2.30, 2.30, 2.30])
    set_row_cant_split(meta_tbl.rows[0])
    meta_items = [
        ("المنصة والقالب", "WordPress + Kadence Theme"),
        ("الإضافات المفعلة", "Elementor • WPForms • Yoast SEO"),
        ("فترة الحملة المقترحة", "7 نوفمبر – 7 ديسمبر 2026"),
    ]
    for j, (k, v) in enumerate(meta_items):
        c = meta_tbl.cell(0, j)
        set_cell_shading(c, HEX_ICE_GRAY)
        set_cell_margins(c, top=90, bottom=90, left=90, right=90)
        set_cell_borders(c, top=("single", 12, HEX_NAVY), bottom=("single", 4, HEX_BORDER),
                         left=("single", 4, HEX_BORDER), right=("single", 4, HEX_BORDER))
        p = c.paragraphs[0]
        set_para_rtl(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        add_mixed_runs(p, k, size_pt=8.8, bold=True, color=C_ORANGE)
        add_p(c, v, size_pt=9.2, bold=True, color=C_NAVY, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)

    # =========================================================================
    # SECTION 01 | SWOT, Competitors, SMART Objectives & KPIs
    # =========================================================================
    add_section_header(
        doc, "01",
        "تحليل SWOT والمنافسين والأهداف الذكية (SMART Objectives & KPIs)",
        "التحليل الاستراتيجي لمتجر Nova Store في السوق المصري وخارطة الأداء الرقمي",
        page_break=True,
    )
    add_p(
        doc,
        "يستهدف متجر Nova Store السوق المصري عبر تقديم إكسسوارات تقنية يومية عملية بأسعار اقتصادية واضحة تتراوح بين 150 و1,800 ج.م تحت شعار Smart Technology for Less. وفيما يلي التحليل الرباعي (SWOT)، ومقارنة المنافسين الرئيسيين، والأهداف الذكية ومؤشرات الأداء لحملة الإطلاق على YouTube.",
        space_after=6,
    )

    add_subhead(doc, "أولًا: التحليل الرباعي (SWOT Analysis)")
    swot_rows = [
        [
            "نقاط القوة (Strengths)",
            "• هوية بصرية تقنية واضحة ومميزة وشعار مباشر (Smart Technology for Less).\n"
            "• استهداف جغرافي مركز في السوق المصري مع نطاق أسعار اقتصادي واضح.\n"
            "• إعدادات دقيقة لحملة YouTube مع ضبط التكرار الأسبوعي عند 5 مرات فقط.\n"
            "• فيديوهات إعلانية قصيرة (15 ثانية) تعرض المنتج وميزته بوضوح وسرعة."
        ],
        [
            "نقاط الضعف (Weaknesses)",
            "• محدودية الميزانية الإعلانية اليومية (200 ج.م/يوم) مقارنة بالعلامات الإلكترونية الكبرى.\n"
            "• الحاجة لمراجعة وتحسين مستمر للفيديوهات المولدة بالذكاء الاصطناعي لتعزيز الثقة الفورية لدى العميل المصري."
        ],
        [
            "الفرص (Opportunities)",
            "• زيادة الإقبال في مصر على المنتجات التقنية الاقتصادية ذات القيمة العملية العالية.\n"
            "• نمو استهلاك فيديوهات YouTube Shorts والإعلانات المرئية القصيرة بين الشباب والأسر."
        ],
        [
            "التهديدات (Threats)",
            "• المنافسة السعرية القوية من متاجر الإلكترونيات والصفحات المتخصصة في السوق المحلي.\n"
            "• احتمال حدوث تشبع إعلاني (Ad Fatigue) إذا تكرر نفس الفيديو الإعلاني دون تنويع إبداعي."
        ],
    ]
    add_styled_table(doc, ["المحور", "تفاصيل التحليل لمتجر Nova Store"], swot_rows, [1.85, 5.05], font_size=9.3)

    add_subhead(doc, "ثانيًا: تحليل المنافسين (Competitor Comparison)")
    comp_rows = [
        ["الأسعار", "اقتصادية (150 – 1,800 ج.م)", "مرتفعة", "متوسطة إلى مرتفعة", "متوسطة"],
        ["الجودة", "عملية مضمونة + ضمان 6 أشهر", "عالية (علامات عالمية)", "جيدة", "متفاوتة"],
        ["التنوع", "5 فئات إكسسوارات يومية متكاملة", "أجهزة كبيرة ولابتوب", "أجهزة منزل ذكي", "ملحقات ألعاب"],
        ["الجمهور", "الطلاب، المستقلون، الموظفون والأسر", "فئة الدخل المرتفع", "محبو المنازل الذكية", "اللاعبون (Gamers)"],
        ["العروض", "باقات طلاب ومستقلين وعروض موسمية", "خصومات موسمية", "عروض محدودة", "عروض ملحقات ألعاب"],
        ["التسويق الرقمي", "فيديوهات YouTube قصيرة 15 ثانية", "إعلانات البحث", "إعلانات Facebook", "محتوى Instagram"],
        ["الميزة الأساسية", "تكنولوجيا ذكية بسعر مناسب بمكان واحد", "الوكالات الرسمية", "التخصص الذكي", "تنوع إكسسوارات الألعاب"],
    ]
    add_styled_table(
        doc,
        ["معيار المقارنة", "Nova Store", "Tech Zone", "Smart Hub", "Gadget Plus"],
        comp_rows,
        [1.15, 1.85, 1.30, 1.30, 1.30],
        highlight_col=1,
        font_size=8.8,
    )

    add_subhead(doc, "ثالثًا: الأهداف الذكية ومؤشرات الأداء الرئيسية (SMART Objectives & KPIs)")
    smart_rows = [
        ["الفترة الزمنية للحملة", "شهر واحد كامل (30 يومًا): من 7 نوفمبر 2026 إلى 7 ديسمبر 2026."],
        ["حجم الظهور المستهدف (Impressions)", "تحقيق 400,000 ظهور إعلاني فعلي على منصة YouTube داخل مصر."],
        ["التكلفة لكل ألف ظهور (Target CPM)", "متوسط تكلفة مستهدفة 15 ج.م لكل 1,000 ظهور وفق ميزانية 6,000 ج.م (6,000 ÷ 15 × 1,000 = 400,000)."],
        ["معدل التكرار الأسبوعي (Frequency Cap)", "ضبط التكرار عند 5 مرات/أسبوع لكل مستخدم لمنع التشبع الإعلاني والحفاظ على جودة التفاعل."],
        ["التحويل والمبيعات (Conversions / Purchases)", "توجيه الزوار المهتمين إلى صفحات المنتجات والباقات لتحقيق طلبات واستفسارات شراء فعلية عبر المتجر."],
    ]
    add_styled_table(doc, ["المؤشر / الهدف (KPI)", "القيمة المستهدفة والتفاصيل التنفيذية"], smart_rows, [2.35, 4.55], font_size=9.3)

    # =========================================================================
    # SECTION 02 | Buyer Personas
    # =========================================================================
    add_section_header(
        doc, "02",
        "شخصيات العملاء المستهدفين (Buyer Personas)",
        "توصيف دقيق للشريحتين الأساسيتين المستهدفتين بحملات ومنتجات Nova Store في مصر",
        page_break=True,
    )
    add_p(
        doc,
        "تعتمد استراتيجية المحتوى والإعلانات في Nova Store على فهم عميق لاحتياجات وسلوك الشرائح الأكثر طلبًا للإكسسوارات الذكية اليومية في مصر، ممثلة في شخصيتين متكاملتين:",
        space_after=6,
    )

    add_subhead(doc, "الشخصية الأولى: كريم — الطالب الجامعي والمستقل (Freelancer)")
    p1_rows = [
        ["الاسم والعمر والمهنة", "كريم — 23 سنة — طالب جامعي / مستقل (Freelancer) مقيم في مصر."],
        ["الاهتمامات التقنية", "الهواتف الذكية، السماعات اللاسلكية، الباور بانك، محتوى التقنية والفيديوهات القصيرة على YouTube."],
        ["الأهداف الشرائية", "الحصول على سماعة عملية وشاحن سريع أو باور بانك يعتمد عليه يوميًا بسعر يناسب ميزانيته الشهرية."],
        ["التحديات ونقاط الألم", "التردد من شراء منتجات غير مجربة عبر الإنترنت، والقلق من ضعف الجودة أو ارتفاع الأسعار في المتاجر الكبرى."],
        ["المنصات الرقمية المفضلة", "YouTube (خاصة Shorts)، وTikTok، وInstagram."],
        ["رسالة Nova Store المناسبة", "باقة الطالب (سماعة لاسلكية + باور بانك + كابل شحن سريع) بسعر اقتصادي مع ضمان 6 أشهر ودفع عند الاستلام."],
    ]
    add_styled_table(doc, ["البُعد التحليلي", "تفاصيل الشخصية الأولى (كريم)"], p1_rows, [1.95, 4.95], font_size=9.5)

    add_subhead(doc, "الشخصية الثانية: إنجي — الموظفة والأم العصرية")
    p2_rows = [
        ["الاسم والعمر والمهنة", "إنجي — 36 سنة — موظفة وأم مقيمة في مصر."],
        ["الاهتمامات التقنية", "تنظيم المهام اليومية، الساعات الذكية، الشواحن السريعة، والمنتجات العملية اليومية والمنزلية."],
        ["الأهداف الشرائية", "شراء احتياجاتها التقنية بسهولة وبسعر مناسب مع وضوح المواصفات، وضمان حقيقي، وسرعة التوصيل للمنزل."],
        ["التحديات ونقاط الألم", "ضيق الوقت بين العمل والأسرة، والحاجة إلى الاطمئنان على موثوقية المتجر وسهولة سياسة الاستبدال."],
        ["المنصات الرقمية المفضلة", "YouTube، وFacebook، وInstagram."],
        ["رسالة Nova Store المناسبة", "عرض سريع في 15 ثانية يوضح الاستخدام العملي والسعر الشفاف بالجنيه المصري مع شحن خلال 24 – 72 ساعة."],
    ]
    add_styled_table(doc, ["البُعد التحليلي", "تفاصيل الشخصية الثانية (إنجي)"], p2_rows, [1.95, 4.95], font_size=9.5)

    # =========================================================================
    # SECTION 03 | Expected Budget (Campaign + Website)
    # =========================================================================
    add_section_header(
        doc, "03",
        "الميزانية المتوقعة للحملة الإعلانية وإنشاء الموقع",
        "التقدير المالي الشامل لحملة YouTube الإعلانية وتكاليف إطلاق وتشغيل متجر WordPress",
        page_break=True,
    )

    add_subhead(doc, "أولًا: ميزانية الحملة الإعلانية (YouTube Video Campaign)")
    camp_rows = [
        ["المنصة الإعلانية", "YouTube (إعلانات فيديو قصيرة مدتها 15 ثانية)", "—"],
        ["فترة التشغيل", "شهر واحد (30 يومًا: من 7 نوفمبر إلى 7 ديسمبر 2026)", "30 يومًا"],
        ["الميزانية اليومية", "تخصيص يومي ثابت لإعلانات الفيديو القصيرة", "200 ج.م / يوم"],
        ["الهدف التسعيري (Target CPM)", "تحقيق 400,000 ظهور بمتوسط 15 ج.م لكل 1,000 ظهور", "15 ج.م / 1,000 ظهور"],
        ["إجمالي ميزانية الحملة الإعلانية", "200 ج.م × 30 يومًا (مخصصة بالكامل لفيديوهات YouTube)", "6,000 جنيه مصري"],
    ]
    add_styled_table(doc, ["البند", "التفاصيل", "التكلفة / القيمة"], camp_rows, [1.90, 3.30, 1.70], total_row_indices=[4], font_size=8.8, pad_v=52, space_after=2)

    add_subhead(doc, "ثانيًا: الميزانية التقديرية لإنشاء وتطوير موقع WordPress")
    web_rows = [
        ["حجز اسم النطاق (Domain)", "نطاق رسمي للمتجر لمدة عام كامل (مثل novastore.eg)", "850 ج.م"],
        ["الاستضافة (WordPress Hosting)", "استضافة سريعة متوافقة مع WordPress وشهادة أمان SSL لمدة عام", "2,650 ج.م"],
        ["تصميم وتطوير المتجر", "تخصيص قالب Kadence وبناء الصفحات بـ Elementor وتهيئة العربية RTL", "3,500 ج.م"],
        ["إضافات الحماية والنماذج والسرعة", "تجهيز WPForms، وإعدادات الأداء والنسخ الاحتياطي والحماية", "1,500 ج.م"],
        ["تحسين محركات البحث (SEO)", "تهيئة Yoast SEO، والكلمات المفتاحية العربية، وخريطة الموقع", "1,000 ج.م"],
        ["الصيانة والدعم الفني", "متابعة وتحديثات تقنية وتأمين الموقع خلال فترة الإطلاق", "1,000 ج.م"],
        ["إجمالي ميزانية إنشاء الموقع", "التكلفة التقديرية الكاملة لإطلاق المتجر الإلكتروني", "10,500 جنيه مصري"],
    ]
    add_styled_table(doc, ["بند التكلفة", "الوصف التفصيلي", "التكلفة التقديرية"], web_rows, [2.05, 3.35, 1.50], total_row_indices=[6], font_size=8.8, pad_v=52, space_after=2)

    add_subhead(doc, "ثالثًا: ملخص الإجمالي الكلي للمشروع")
    sum_rows = [
        ["ميزانية إنشاء وتطوير الموقع الإلكتروني (WordPress)", "63.6%", "10,500 جنيه مصري"],
        ["ميزانية الحملة الإعلانية (YouTube — شهر واحد)", "36.4%", "6,000 جنيه مصري"],
        ["الإجمالي الكلي لمشروع Nova Store", "100%", "16,500 جنيه مصري"],
    ]
    add_styled_table(doc, ["محور الإنفاق", "النسبة", "الإجمالي"], sum_rows, [3.75, 1.15, 2.00], total_row_indices=[2], font_size=9.2, pad_v=55, space_after=3)

    add_callout(
        doc,
        "ملاحظة تطبيقية هامة:",
        "الأرقام الواردة أعلاه تمثل الميزانية التقديرية لإطلاق المتجر تجاريًا في السوق المصري، بينما تم بناء وتشغيل النموذج التطبيقي الحالي من متجر Nova Store بالكامل محليًا عبر WordPress مجانًا لأغراض الدراسة والتطبيق العملي دون أي تكاليف مدفوعة.",
        border_hex=HEX_BLUE,
        bg_hex=HEX_ICE_BLUE,
        add_spacer=False,
    )

    # =========================================================================
    # SECTION 04 | 6 Real Frontend Website Screenshots
    # =========================================================================
    add_section_header(
        doc, "04",
        "6 لقطات شاشة حقيقية توضح منتجات وامتيازات Nova Store",
        "لقطات مباشرة من الموقع الفعلي المبني بـ WordPress وقالب Kadence بدقة 1440×900 واتجاه RTL كامل",
        page_break=True,
    )
    add_p(
        doc,
        "توضح اللقطات الست التالية الواجهات الحية لمتجر Nova Store بعد تشغيله وتخصيصه بالكامل، مع إبراز خطوط المنتجات الخمسة، والأسعار الحقيقية بالجنيه المصري، ومقارنة القيمة أمام المنافسين، وباقات الطلاب والمستقلين، ودليل التقنية، ونموذج الطلب الفعلي:",
        space_after=4,
    )

    site_figs = [
        (
            "01_home.png",
            "الشكل (1): الصفحة الرئيسية لمتجر Nova Store (Home Page)",
            "تُظهر الهيدر المخصص بقالب Kadence، والواجهة الرئيسية بالكحلي العميق (#0F172A) مع شعار Smart Technology for Less، وشريط الفئات الخمس بأسعارها الحقيقية بالجنيه المصري (150 – 1,800 ج.م)، ومميزات الشحن والضمان.",
            False,
        ),
        (
            "02_products_features.png",
            "الشكل (2): صفحة «منتجاتنا ومميزاتنا» (Products & Features — الصفحة الجديدة)",
            "الصفحة الجديدة المضافة إلى القائمة الرئيسية (الرابط /products-features/)، وتعرض الكتالوج البصري وبطاقات الفئات الخمس (سماعات لاسلكية، ساعات ذكية، شواحن سريعة، باور بانك، ملحقات تقنية) مع الضمان وأزرار «اطلب الآن».",
            True,
        ),
        (
            "03_why_nova.png",
            "الشكل (3): صفحة «لماذا Nova Store؟» (Competitive Value Comparison)",
            "تبرز الركائز الأربع للمتجر (الأسعار الاقتصادية، الجودة العملية، تنوع الإكسسوارات اليومية، تجربة الشراء السهلة) وجدول المقارنة المباشرة أمام Tech Zone وSmart Hub وGadget Plus.",
            True,
        ),
        (
            "04_offers_bundles.png",
            "الشكل (4): صفحة «العروض والحملات» (Offers, Bundles & YouTube Demos)",
            "تعرض باقة الطالب (سماعة لاسلكية + باور بانك + كابل شحن سريع بسعر 1,390 ج.م)، وباقة المستقل، وعروض نوفمبر وديسمبر، وقسم فيديوهات العرض السريعة (15 ثانية) على YouTube وReels.",
            True,
        ),
        (
            "05_blog_post.png",
            "الشكل (5): صفحة المقالة المنشورة في المدونة (Published Blog Post)",
            "تعرض المقالة الجديدة «كيف تختار أفضل الإكسسوارات الذكية اليومية بسعر مناسب في مصر؟ دليل Nova Store» مع الصورة البارزة، وتصنيف «دليل التقنية»، والوسوم، والدليل العملي الكامل.",
            True,
        ),
        (
            "06_contact_footer.png",
            "الشكل (6): صفحة «اطلب وتواصل معنا» والفوتر المخصص (WPForms & Kadence Footer)",
            "تُظهر نموذج الطلب والاستفسار الفعلي المبني بإضافة WPForms Lite (الاسم، الهاتف، المحافظة، المنتج المطلوب، الملاحظات) مع تفاصيل الشحن داخل مصر، والفوتر الكحلي ثلاثي الأعمدة.",
            True,
        ),
    ]
    for idx, (fname, title, cap, pb) in enumerate(site_figs):
        # Keep each full-page storefront capture crisp and fit cleanly on its page
        mh = 6.10 if idx == 0 else 7.80
        add_figure(doc, os.path.join(SITE_DIR, fname), title, cap, max_w=6.40, max_h=mh, page_break_before=pb, add_spacer=False)

    # =========================================================================
    # SECTION 05 | New Post, New Page & Main Menu
    # =========================================================================
    add_section_header(
        doc, "05",
        "إنشاء مقالة جديدة (Post) وصفحة جديدة (Page) وإضافتها إلى القائمة الرئيسية",
        "توثيق خطوات النشر وتهيئة المحتوى والـ SEO وربط الصفحات داخل لوحة تحكم WordPress",
        page_break=True,
    )

    add_subhead(doc, "أولًا: تفاصيل المقالة الجديدة (New Blog Post)")
    post_meta = [
        ["عنوان المقالة", "كيف تختار أفضل الإكسسوارات الذكية اليومية بسعر مناسب في مصر؟ دليل Nova Store"],
        ["التصنيف (Category)", "دليل التقنية (مع إلغاء تحديد التصنيف الافتراضي Uncategorized)"],
        ["الوسوم (Tags)", "سماعات لاسلكية، ساعات ذكية، باور بانك، شواحن سريعة، Nova Store"],
        ["الصورة البارزة (Featured Image)", "صورة أسلوب الحياة التقني (blog.jpg) مرفوعة في مكتبة الوسائط بنص بديل عربي."],
        ["إعدادات Yoast SEO", "الكلمة المفتاحية: الإكسسوارات الذكية | عنوان SEO عربي | وصف ميتا (Meta Description) مهيأ لمحركات البحث."],
        ["ملخص المحتوى", "دليل عملي للطلاب والمستقلين والموظفين في مصر يشرح معايير اختيار السماعات والساعات والشواحن والباور بانك بأسعار 150 – 1,800 ج.م، ويختتم بشعار: Nova Store – Smart Technology for Less."],
    ]
    add_styled_table(doc, ["العنصر", "التفاصيل التطبيقية"], post_meta, [2.05, 4.85], font_size=8.9, pad_v=55, space_after=2)

    add_subhead(doc, "ثانيًا: إنشاء الصفحة الجديدة «منتجاتنا ومميزاتنا» وإضافتها إلى القائمة الرئيسية")
    add_bullet(doc, "إنشاء الصفحة (Pages > Add New):", "تم إنشاء صفحة «منتجاتنا ومميزاتنا» بالرابط الدائم /products-features/ وتضمين صورة الكتالوج (catalog.jpg) وبطاقات الفئات الخمس بالأسعار والضمان وأزرار الطلب المباشر.", size_pt=9.4, space_after=2)
    add_bullet(doc, "إعداد القائمة الرئيسية (Appearance > Menus):", "تم إنشاء «القائمة الرئيسية» وتعيينها كموضع Primary Menu في قالب Kadence لتضم الصفحات السبع بالترتيب: الرئيسية | من نحن | منتجاتنا ومميزاتنا | لماذا Nova Store؟ | العروض والحملات | المدونة | اطلب وتواصل معنا.", size_pt=9.4, space_after=3)

    add_figure(
        doc,
        os.path.join(STEP_DIR, "step04_new_page_editor.png"),
        "خطوة (4): تحرير الصفحة الجديدة «منتجاتنا ومميزاتنا» داخل محرر صفحات WordPress",
        "يظهر عنوان الصفحة، والاسم اللطيف (products-features)، وحالة النشر، ومعاينة محتوى الصفحة داخل لوحة التحكم.",
        max_w=5.10, max_h=2.85, page_break_before=False, add_spacer=False,
    )
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step05_main_menu.png"),
        "خطوة (5): إدارة القائمة الرئيسية (Appearance > Menus)",
        "تظهر جميع الصفحات السبع — بما فيها الصفحة الجديدة «منتجاتنا ومميزاتنا» — مرتبة ومربوطة بالقائمة الرئيسية للموقع.",
        max_w=6.00, max_h=3.55, page_break_before=True, add_spacer=True,
    )
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step06_new_post_editor.png"),
        "خطوة (6): تحرير المقالة الجديدة داخل محرر مقالات WordPress مع Yoast SEO",
        "يظهر عنوان المقالة، والمحتوى العملي، والاسم اللطيف (smart-accessories-buying-guide-egypt)، وتهيئة إضافة Yoast SEO.",
        max_w=6.00, max_h=3.55, page_break_before=False, add_spacer=False,
    )

    # =========================================================================
    # SECTION 06 | Customizing Header & Footer
    # =========================================================================
    add_section_header(
        doc, "06",
        "تخصيص الهيدر (Header) والفوتر (Footer)",
        "توثيق التخصيص المباشر عبر أداتي Kadence Header Builder وKadence Footer Builder",
        page_break=True,
    )
    add_p(
        doc,
        "تم بناء الهيدر والفوتر بالكامل عبر أداة السحب والإفلات الأصلية في قالب Kadence داخل مسار Appearance > Customize بما يعكس الهوية البصرية الجريئة لمتجر Nova Store ويضمن تجربة تنقل سلسة باللغة العربية (RTL):",
        space_after=5,
    )

    hf_rows = [
        ["الشريط العلوي للهيدر (Top Bar)", "خلفية كحلي عميق (#0F172A) بارتفاع 40px تتضمن شريط الشحن السريع والضمان على اليمين، وأيقونات YouTube وInstagram وFacebook وTikTok على اليسار."],
        ["الشريط الرئيسي للهيدر (Main Header)", "خلفية بيضاء نقية (#FFFFFF) مع شعار Nova Store الشفاف (logo.png) على اليمين، والقائمة الرئيسية العربية في المنتصف، وزر «تسوق الآن» بالبرتقالي (#F97316) على اليسار، مع تفعيل الهيدر الثابت (Sticky Header)."],
        ["الفوتر الأوسط ثلاثي الأعمدة (3-Column Footer)", "خلفية كحلي عميق (#0F172A): العمود الأول يضم شعار Nova Store والشعار التسويقي، والعمود الثاني روابط المتجر السريعة، والعمود الثالث البريد support@novastore.eg وأيقونات التواصل باللون الأزرق (#1D4ED8) تتحول للبرتقالي (#F97316) عند المرور."],
        ["شريط حقوق النشر السفلي (Bottom Footer)", "فاصل علوي برتقالي (#F97316) ونص حقوق النشر الموحد في المنتصف: © 2026 Nova Store. All Rights Reserved."],
    ]
    add_styled_table(doc, ["المكوّن", "التخصيصات المنفذة داخل Kadence Customizer"], hf_rows, [2.15, 4.75], font_size=9.2)

    add_figure(
        doc,
        os.path.join(STEP_DIR, "step07_kadence_header.png"),
        "خطوة (7): تخصيص الهيدر عبر Kadence Header Builder",
        "تظهر صفوف الهيدر (Top Bar وMain Row) بعناصر Logo وPrimary Navigation وButton وSocial وHTML مع المعاينة الحية الفورية.",
        max_w=6.15, max_h=3.65, page_break_before=False, add_spacer=False,
    )
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step08_kadence_footer.png"),
        "خطوة (8): تخصيص الفوتر ثلاثي الأعمدة عبر Kadence Footer Builder",
        "يظهر توزيع الأعمدة الثلاثة (Widget 1، Widget 2، Widget 3 + Social) وصف Copyright السفلي مع المعاينة الحية للفوتر الكحلي.",
        max_w=6.30, max_h=4.00, page_break_before=True, add_spacer=False,
    )

    # =========================================================================
    # SECTION 07 | Theme Selection (Kadence), Design Elements & Plugins
    # =========================================================================
    add_section_header(
        doc, "07",
        "اختيار القالب (Kadence Theme) وأسباب اختياره وعناصره والإضافات",
        "الأساس التقني وتفاصيل الهوية البصرية ومنظومة الإضافات الداعمة لمتجر Nova Store",
        page_break=True,
    )

    add_subhead(doc, "أولًا: أسباب اختيار قالب Kadence Theme")
    reasons = [
        ("سرعة تحميل فائقة للمتاجر الإلكترونية:", "يعتمد Kadence على كود خفيف ونظيف بدون مكتبات زائدة، مما يرفع سرعة تصفح المنتجات ويقلل معدل الارتداد (Bounce Rate)."),
        ("توافق ممتاز مع Elementor وWooCommerce:", "يعمل بسلاسة كاملة مع محرر الصفحات Elementor ومهيأ تمامًا للتوسع المستقبلي بإضافة WooCommerce."),
        ("دعم أصلي كامل للغة العربية واتجاه RTL:", "يعكس القوائم والأعمدة والهوامش تلقائيًا دون الحاجة لتعديلات معقدة."),
        ("أداة Kadence Header & Footer Builder مجانية ومرنة:", "تتيح بناء هيدر احترافي وفوتر ثلاثي الأعمدة بالسحب والإفلات المباشر."),
        ("لوحة ألوان عالمية (Global Palette):", "توحيد ألوان الهوية البصرية (#1D4ED8 و#F97316 و#0F172A و#F8FAFC) على مستوى الموقع بالكامل من مكان واحد."),
        ("تصميم متجاوب بالكامل (Responsive Design):", "يتكيف تلقائيًا مع الهواتف والأجهزة اللوحية وشاشات الحاسوب لخدمة المتسوق المصري عبر الموبايل."),
    ]
    for lead, body in reasons:
        add_bullet(doc, lead, body, size_pt=9.1, space_after=2)

    add_subhead(doc, "ثانيًا: عناصر التصميم المطبقة داخل القالب")
    design_rows = [
        ["الألوان (Colors)", "الأزرق الملكي #1D4ED8 (أساسي)، البرتقالي #F97316 (تفاعلي/أسعار)، الكحلي العميق #0F172A (خلفيات وعناوين)، الرمادي الثلجي #F8FAFC / #EFF6FF (سطوح)، والأبيض #FFFFFF."],
        ["الخطوط (Typography)", "خط Google العربي IBM Plex Sans Arabic (أوزان 400 / 600 / 700) لمظهر تقني هندسي واضح وسهل القراءة."],
        ["الهيدر والفوتر (Header & Footer)", "هيدر أبيض ثابت + شريط علوي كحلي وزر برتقالي «تسوق الآن»، وفوتر كحلي ثلاثي الأعمدة مع أيقونات التواصل."],
        ["التخطيط والأزرار (Layout & Buttons)", "تخطيط عريض (Fullwidth) مع بطاقات مستديرة الحواف وأزرار Pill بارزة عالية التباين (High-Contrast CTAs)."],
        ["الاستجابة للشاشات (Responsive Design)", "تحوّل تلقائي لشبكة المنتجات من 5 أعمدة على الحاسوب إلى عمودين على الأجهزة اللوحية والهواتف مع قائمة جوال منزلقة."],
    ]
    add_styled_table(doc, ["عنصر التصميم", "التطبيق الفعلي في متجر Nova Store"], design_rows, [1.95, 4.95], font_size=8.6, pad_v=48, space_after=2)

    add_subhead(doc, "ثالثًا: الإضافات المثبتة والمفعّلة (Active Plugins)")
    plug_rows = [
        ["Elementor", "بناء وتنسيق الصفحات التفاعلية وتصميم واجهات المتجر بمرونة عالية مع توافق كامل مع Kadence."],
        ["WPForms Lite", "إنشاء «نموذج الطلب والاستفسار – Nova Store» (الاسم، الهاتف، المحافظة، المنتج، الملاحظات) وتضمينه في صفحة التواصل."],
        ["Yoast SEO", "تحسين ظهور الموقع والمقالات في محركات البحث عبر ضبط الكلمة المفتاحية، وعنوان SEO، والوصف التعريفي العربي."],
    ]
    add_styled_table(doc, ["الإضافة (Plugin)", "الدور الوظيفي داخل المتجر"], plug_rows, [1.75, 5.15], font_size=8.8, pad_v=48, space_after=0)

    # Admin screenshots step01, step02, step03
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step01_wp_settings.png"),
        "خطوة (1): الإعدادات العامة لـ WordPress (Settings > General)",
        "تظهر إعدادات اسم الموقع (Nova Store)، وسطر الوصف (Smart Technology for Less – تكنولوجيا ذكية بسعر أقل)، وأيقونة الموقع، واللغة العربية.",
        max_w=6.00, max_h=3.55, page_break_before=True, add_spacer=True,
    )
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step02_theme_kadence.png"),
        "خطوة (2): تثبيت وتفعيل قالب Kadence (Appearance > Themes)",
        "يظهر قالب Kadence مثبتًا ومفعّلًا كقالب نشط لمتجر Nova Store.",
        max_w=6.00, max_h=3.55, page_break_before=False, add_spacer=False,
    )
    add_figure(
        doc,
        os.path.join(STEP_DIR, "step03_plugins_active.png"),
        "خطوة (3): الإضافات المفعّلة (Plugins > Installed Plugins)",
        "تظهر الإضافات الثلاث المطلوبة (Elementor وWPForms Lite وYoast SEO) مثبتة ومفعّلة بالكامل.",
        max_w=6.25, max_h=4.00, page_break_before=True, add_spacer=False,
    )

    os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
    doc.save(OUT_DOCX)
    print("Saved:", OUT_DOCX)


if __name__ == "__main__":
    build()
