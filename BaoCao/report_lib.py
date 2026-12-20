# -*- coding: utf-8 -*-
"""Helper dựng báo cáo DOCX (python-docx) cho đồ án NT521 - nhóm 04."""
import os
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figures")
OUT_DOCX = os.path.join(BASE, "NT521_Nhom04_BaoCao.docx")

NAVY = RGBColor(0x0B, 0x25, 0x45)
BLUE = RGBColor(0x1D, 0x4E, 0x89)
TEAL = RGBColor(0x0E, 0x74, 0x90)
ORANGE = RGBColor(0xB4, 0x53, 0x09)
GREY = RGBColor(0x64, 0x74, 0x8B)
DARK = RGBColor(0x1F, 0x29, 0x37)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Times New Roman"
CODE_FONT = "Consolas"
MEMBERS = [
    ("1", "Nguyễn Hoàng Long", "24521005"),
    ("2", "Lâm Tú Lan", "24520943"),
    ("3", "Nguyễn Lê Thành Nam", "24521113"),
    ("4", "Dương Phạm Trần Nguyên", "24521175"),
]


# --------------------------------------------------------------------------- low-level XML
def _shade_paragraph(para, fill):
    pPr = para._p.get_or_add_pPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    pPr.append(sh)


def _shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill)
    tcPr.append(sh)


def _cell_margins(cell, top=60, bottom=60, left=90, right=90):
    tcPr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for k, v in (("top", top), ("bottom", bottom), ("start", left), ("end", right)):
        e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); mar.append(e)
    tcPr.append(mar)


def _repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:tblHeader"); e.set(qn("w:val"), "true"); trPr.append(e)


def _no_split(row):
    trPr = row._tr.get_or_add_trPr()
    e = OxmlElement("w:cantSplit"); e.set(qn("w:val"), "true"); trPr.append(e)


def _add_field(run, instr, placeholder=""):
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = instr
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t"); t.text = placeholder
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2); run._r.append(t); run._r.append(f3)


def _set_font(run, name=FONT, size=13, bold=None, italic=None, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts"); rPr.append(rFonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)
    if name == CODE_FONT:
        rPr_cs = OxmlElement("w:szCs"); rPr_cs.set(qn("w:val"), str(int(size * 2))); rPr.append(rPr_cs)


# --------------------------------------------------------------------------- inline markup
_TOKEN = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def add_rich(para, text, size=13, color=None, italic=False, bold=False):
    """Hỗ trợ **đậm** và `code` trong văn bản."""
    for part in _TOKEN.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            r = para.add_run(part[2:-2]); _set_font(r, FONT, size, True, italic, color or DARK)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            r = para.add_run(part[1:-1]); _set_font(r, CODE_FONT, size - 1.6, bold, False, ORANGE)
        else:
            r = para.add_run(part); _set_font(r, FONT, size, bold, italic, color or DARK)


class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_no = 0
        self.tab_no = 0
        self.chapter = None
        self._setup()

    # --------------------------------------------------------------------- setup
    def _setup(self):
        d = self.doc
        st = d.styles
        normal = st["Normal"]
        normal.font.name = FONT; normal.font.size = Pt(13)
        normal.font.color.rgb = DARK
        rpr = normal.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rf.set(qn(a), FONT)
        pf = normal.paragraph_format
        pf.line_spacing = 1.45; pf.space_after = Pt(6); pf.space_before = Pt(0)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        for name, size, color, before, after, italic in [
            ("Heading 1", 16, NAVY, 6, 10, False),
            ("Heading 2", 14, BLUE, 12, 5, False),
            ("Heading 3", 13, TEAL, 8, 3, False),
        ]:
            h = st[name]
            h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True
            h.font.italic = italic; h.font.color.rgb = color
            h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after)
            h.paragraph_format.line_spacing = 1.2
            h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            h.paragraph_format.keep_with_next = True
            rpr = h.element.get_or_add_rPr()
            rf = rpr.find(qn("w:rFonts"))
            if rf is None:
                rf = OxmlElement("w:rFonts"); rpr.append(rf)
            for a in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
                rf.set(qn(a), FONT)

        sec = d.sections[0]
        sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.2); sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.8); sec.right_margin = Cm(2.0)
        sec.header_distance = Cm(1.1); sec.footer_distance = Cm(1.1)
        sec.different_first_page_header_footer = True
        sec.first_page_header.is_linked_to_previous = False
        sec.first_page_footer.is_linked_to_previous = False

        # header
        hp = sec.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = hp.add_run("NT521 – Lập trình an toàn   |   Nhóm 04   |   Tái hiện & mở rộng ExploitGen")
        _set_font(r, FONT, 9, False, True, GREY)
        pPr = hp._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr"); bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "4"); bottom.set(qn("w:color"), "A0AEC0")
        pbdr.append(bottom); pPr.append(pbdr)

        # footer
        fp = sec.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run("Trang "); _set_font(r, FONT, 9, False, False, GREY)
        rf = fp.add_run(); _set_font(rf, FONT, 9, False, False, GREY)
        _add_field(rf, "PAGE", "1")
        r = fp.add_run(" / "); _set_font(r, FONT, 9, False, False, GREY)
        rn = fp.add_run(); _set_font(rn, FONT, 9, False, False, GREY)
        _add_field(rn, "NUMPAGES", "1")

        d.core_properties.title = "Tái hiện và mở rộng ExploitGen – Báo cáo đồ án NT521"
        d.core_properties.author = "Nhóm 04 – NT521"
        d.core_properties.subject = "NT521 Lập trình an toàn"
        d.core_properties.keywords = "ExploitGen, CodeBERT, exploit code generation, NT521"

    # --------------------------------------------------------------------- basic blocks
    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, new_page=True):
        h = self.doc.add_heading(text, level=1)
        if new_page:
            h.paragraph_format.page_break_before = True
        m = re.match(r"CHƯƠNG\s+(\d+)", text)
        self.chapter = m.group(1) if m else None
        self.fig_no = 0
        self.tab_no = 0
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)
        return h

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text, indent=True, size=13, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, italic=False):
        para = self.doc.add_paragraph()
        para.alignment = align
        if indent:
            para.paragraph_format.first_line_indent = Cm(1.0)
        para.paragraph_format.space_after = Pt(space_after)
        add_rich(para, text, size=size, italic=italic)
        return para

    def bullets(self, items, style="List Bullet", size=13):
        for it in items:
            para = self.doc.add_paragraph(style=style)
            para.paragraph_format.space_after = Pt(2)
            para.paragraph_format.line_spacing = 1.3
            para.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_rich(para, it, size=size)

    def numbered(self, items):
        self.bullets(items, style="List Number")

    def caption(self, text, before=2, after=8, keep_with_next=False):
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(before)
        para.paragraph_format.space_after = Pt(after)
        para.paragraph_format.line_spacing = 1.15
        if keep_with_next:
            para.paragraph_format.keep_with_next = True
        add_rich(para, text, size=11, italic=True, color=GREY)

    def figure(self, filename, caption, width_cm=16.0):
        self.fig_no += 1
        num = f"{self.chapter}.{self.fig_no}" if self.chapter else str(self.fig_no)
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_before = Pt(6); para.paragraph_format.space_after = Pt(2)
        para.paragraph_format.keep_with_next = True
        run = para.add_run()
        run.add_picture(os.path.join(FIG, filename), width=Cm(width_cm))
        self.caption(f"**Hình {num}.** {caption}")

    def table(self, headers, rows, caption, widths=None, font_size=10.5, header_size=10.5,
              bold_rows=(), align="center", first_col_left=True, numbered=True):
        if numbered:
            self.tab_no += 1
            num = f"{self.chapter}.{self.tab_no}" if self.chapter else str(self.tab_no)
            self.caption(f"**Bảng {num}.** {caption}", before=8, after=3, keep_with_next=True)
        else:
            self.caption(caption, before=8, after=3, keep_with_next=True)
        t = self.doc.add_table(rows=1, cols=len(headers))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        hdr = t.rows[0]
        _repeat_header(hdr); _no_split(hdr)
        for i, h in enumerate(headers):
            c = hdr.cells[i]
            _shade_cell(c, "0B2545"); _cell_margins(c)
            para = c.paragraphs[0]; para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.1
            r = para.add_run(str(h)); _set_font(r, FONT, header_size, True, False, WHITE)
        for ri, row in enumerate(rows):
            cells = t.add_row().cells
            _no_split(t.rows[-1])
            if ri in bold_rows:
                _shade_cell(cells[0], "FEF3C7")
            elif ri % 2 == 1:
                for c in cells:
                    _shade_cell(c, "F1F5F9")
            for ci, val in enumerate(row):
                c = cells[ci]; _cell_margins(c)
                if ri in bold_rows:
                    _shade_cell(c, "FEF3C7")
                para = c.paragraphs[0]
                para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.12
                para.alignment = WD_ALIGN_PARAGRAPH.LEFT if (align == "left" or (first_col_left and ci == 0)) else WD_ALIGN_PARAGRAPH.CENTER
                bold = ri in bold_rows
                add_rich(para, str(val), size=font_size, color=DARK, bold=bold)
        if widths:
            total = sum(widths)
            usable = 16.2  # cm
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(usable * w / total)
        spacer = self.doc.add_paragraph(); spacer.paragraph_format.space_after = Pt(2)
        return t

    def code(self, text, size=9.2):
        para = self.doc.add_paragraph()
        para.paragraph_format.left_indent = Cm(0.35); para.paragraph_format.right_indent = Cm(0.2)
        para.paragraph_format.space_before = Pt(4); para.paragraph_format.space_after = Pt(6)
        para.paragraph_format.line_spacing = 1.0
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
        _shade_paragraph(para, "F1F5F9")
        pPr = para._p.get_or_add_pPr()
        pbdr = OxmlElement("w:pBdr"); left = OxmlElement("w:left")
        left.set(qn("w:val"), "single"); left.set(qn("w:sz"), "18")
        left.set(qn("w:space"), "6"); left.set(qn("w:color"), "0E7490")
        pbdr.append(left); pPr.append(pbdr)
        lines = text.strip("\n").split("\n")
        for i, line in enumerate(lines):
            r = para.add_run(line if line else " ")
            _set_font(r, CODE_FONT, size, False, False, RGBColor(0x0F, 0x17, 0x2A))
            if i < len(lines) - 1:
                r.add_break()

    def note(self, title, text, fill="FFFBEB", border="F59E0B"):
        t = self.doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.rows[0].cells[0]
        _shade_cell(c, fill); _cell_margins(c, 110, 110, 160, 160)
        tcPr = c._tc.get_or_add_tcPr()
        borders = OxmlElement("w:tcBorders")
        for side in ("top", "bottom", "right"):
            e = OxmlElement(f"w:{side}"); e.set(qn("w:val"), "nil"); borders.append(e)
        e = OxmlElement("w:left"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), "24")
        e.set(qn("w:color"), border); borders.append(e)
        tcPr.append(borders)
        para = c.paragraphs[0]
        para.paragraph_format.space_after = Pt(0); para.paragraph_format.line_spacing = 1.3
        r = para.add_run(title + " "); _set_font(r, FONT, 11.5, True, False, NAVY)
        add_rich(para, text, size=11.5)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def toc(self):
        para = self.doc.add_paragraph()
        run = para.add_run(); _set_font(run, FONT, 12)
        _add_field(run, 'TOC \\o "1-3" \\h \\z \\u', "Mục lục sẽ được cập nhật khi mở bằng Word (F9).")

    def save(self):
        self.doc.save(OUT_DOCX)
        return OUT_DOCX
