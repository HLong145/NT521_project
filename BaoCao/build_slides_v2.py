# -*- coding: utf-8 -*-
"""Bộ slide bảo vệ NT521 — thiết kế hiện đại, chữ lớn cho trình chiếu lớp học.

Nguyên tắc:
- Nền sáng #F5F7FA, thẻ trắng/pastel bo góc, màu nhấn teal + amber.
- Chữ nội dung tối thiểu 15-17pt, bảng 15-16pt, tiêu đề 28-30pt.
- Mỗi slide một thông điệp; bớt chữ, tăng khoảng thở.
"""
import os
import re
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figures")
OUT = os.environ.get("SLIDE_OUT", os.path.join(BASE, "NT521_Nhom04_Slide.pptx"))

# palette
BG = RGBColor(0xF5, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x14, 0x21, 0x3D)
BODY = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BORDER = RGBColor(0xDC, 0xE3, 0xEC)
ACCENT = RGBColor(0x0E, 0x74, 0x90)
ACCENT_DARK = RGBColor(0x0B, 0x5A, 0x70)
AMBER = RGBColor(0xD9, 0x77, 0x06)
ROSE = RGBColor(0xBE, 0x3A, 0x2E)
SOFT_TEAL = RGBColor(0xE0, 0xF2, 0xF1)
SOFT_AMBER = RGBColor(0xFE, 0xF3, 0xC7)
SOFT_BLUE = RGBColor(0xE0, 0xEC, 0xF8)
SOFT_ROSE = RGBColor(0xFC, 0xE8, 0xE6)
NAVY = RGBColor(0x0F, 0x27, 0x40)
NAVY_SOFT = RGBColor(0x16, 0x3B, 0x5C)
NAVY_FAINT = RGBColor(0x1C, 0x47, 0x6A)
LIGHT_TEXT = RGBColor(0xC9, 0xDC, 0xEB)
TEAL_LIGHT = RGBColor(0x7F, 0xD1, 0xC8)
WHITE_SOFT = RGBColor(0xF1, 0xF5, 0xF9)
ROW_ALT = RGBColor(0xF1, 0xF5, 0xF9)

C_BORDER = "DCE3EC"

TITLE_FONT = "Segoe UI"
SANS = "Segoe UI"
MONO = "Consolas"

SW, SH = 13.333, 7.5
M = 0.7
TOTAL = 22

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]
prs.core_properties.title = "Tái hiện và mở rộng ExploitGen"
prs.core_properties.author = "Nhóm 04 — NT521"
prs.core_properties.subject = "Báo cáo đồ án cuối kỳ NT521 - Lập trình an toàn"

TOK = re.compile(r"(\*\*.+?\*\*|`.+?`)")


# --------------------------------------------------------------------------- helpers
def rich(p, text, size=18, color=BODY, font=SANS, bold=False, italic=False):
    for part in TOK.split(text):
        if not part:
            continue
        r = p.add_run()
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            r.text = part[2:-2]
            r.font.bold = True
            r.font.name = font
            r.font.size = Pt(size)
            r.font.color.rgb = color
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            r.text = part[1:-1]
            r.font.name = MONO
            r.font.size = Pt(size * 0.9)
            r.font.bold = bold
            r.font.color.rgb = ACCENT
        else:
            r.text = part
            r.font.bold = bold
            r.font.italic = italic
            r.font.name = font
            r.font.size = Pt(size)
            r.font.color.rgb = color


def tx(slide, x, y, w, h, content, size=18, color=BODY, font=SANS, bold=False,
       align=PP_ALIGN.LEFT, spacing=1.12, anchor=MSO_ANCHOR.TOP, italic=False,
       space_after=0, spc=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = content if isinstance(content, list) else [content]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        rich(p, para, size=size, color=color, font=font, bold=bold, italic=italic)
        if spc is not None:
            for r in p.runs:
                r.font._element.set("spc", str(spc))
    return tb


def set_bg(slide, color=BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def rect(slide, x, y, w, h, fill=WHITE, line=None, rounded=False, radius=0.08,
         line_w=1.0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sp = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        try:
            sp.adjustments[0] = radius
        except Exception:
            pass
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    return sp


def card(slide, x, y, w, h, fill=WHITE, line=BORDER, rounded=True, radius=0.07):
    return rect(slide, x, y, w, h, fill=fill, line=line, rounded=rounded, radius=radius)


def badge(slide, x, y, d, text, fill=ACCENT, color=WHITE, size=13):
    sp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    sp.line.fill.background()
    sp.shadow.inherit = False
    tf = sp.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = SANS
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    return sp


def pill(slide, x, y, text, fill=SOFT_TEAL, color=ACCENT, size=11, h=0.34,
         bold=True, w=None):
    if w is None:
        w = max(1.1, len(text) * size * 0.0086 + 0.36)
    sp = rect(slide, x, y, w, h, fill=fill, line=None, rounded=True, radius=0.5)
    tf = sp.text_frame
    tf.word_wrap = False
    tf.margin_left = tf.margin_right = Inches(0.08)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    rich(p, text, size=size, color=color, bold=bold)
    return sp


def footer(slide, source, page, total=TOTAL, dark=False):
    c_line = NAVY_SOFT if dark else BORDER
    c_text = LIGHT_TEXT if dark else MUTED
    ln = slide.shapes.add_connector(1, Inches(M), Inches(7.02), Inches(SW - M), Inches(7.02))
    ln.line.color.rgb = c_line
    ln.line.width = Pt(0.75)
    tx(slide, M, 7.1, 10.5, 0.26, source, size=10, color=c_text)
    tx(slide, 11.1, 7.1, 1.53, 0.26, f"{page:02d} / {total}", size=10, color=c_text,
       align=PP_ALIGN.RIGHT)


def header(slide, kicker_text, title_text, page_no, source, title_size=29):
    set_bg(slide, BG)
    pill(slide, M, 0.36, kicker_text.upper(), size=10.5, h=0.32)
    tx(slide, M, 0.78, 11.93, 0.88, title_text, size=title_size, color=INK,
       font=TITLE_FONT, bold=True, spacing=1.0)
    rect(slide, M, 1.62, 1.15, 0.065, fill=ACCENT)
    footer(slide, source, page_no)
    return slide


def page(kicker_text, title_text, page_no, source, title_size=29):
    s = prs.slides.add_slide(BLANK)
    return header(s, kicker_text, title_text, page_no, source, title_size)


def stat_card(slide, x, y, w, h, big, label, big_size=34, fill=WHITE, accent=ACCENT,
              line=BORDER):
    card(slide, x, y, w, h, fill=fill, line=line)
    tx(slide, x + 0.2, y + 0.14, w - 0.4, 0.62, big, size=big_size, color=accent,
       font=TITLE_FONT, bold=True, spacing=0.95)
    tx(slide, x + 0.2, y + 0.14 + big_size / 72 * 0.98, w - 0.4, h - 0.65, label,
       size=14.5, color=MUTED, spacing=1.15)


def code_panel(slide, x, y, w, h, text, size=14.5, label=None, fill=WHITE,
               label_color=ACCENT):
    card(slide, x, y, w, h, fill=fill, line=BORDER)
    ty = y + 0.2
    if label:
        rect(slide, x + 0.22, y + 0.2, 0.06, 0.24, fill=ACCENT)
        tx(slide, x + 0.38, y + 0.17, w - 0.55, 0.26, label.upper(), size=10.5,
           color=label_color, bold=True, spc=80)
        ty = y + 0.52
    tb = slide.shapes.add_textbox(Inches(x + 0.24), Inches(ty), Inches(w - 0.45),
                                  Inches(h - (ty - y) - 0.12))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.28
        p.space_after = Pt(0)
        r = p.add_run()
        r.text = line
        r.font.name = MONO
        r.font.size = Pt(size)
        r.font.color.rgb = BODY


def _border(cell, edge, color=None, width=0.6):
    tcPr = cell._tc.get_or_add_tcPr()
    tag = qn("a:ln" + edge)
    for e in tcPr.findall(tag):
        tcPr.remove(e)
    ln = etree.Element(tag)
    ln.set("w", str(int(width * 12700)))
    ln.set("cap", "flat")
    ln.set("cmpd", "sng")
    ln.set("algn", "ctr")
    if color is None:
        etree.SubElement(ln, qn("a:noFill"))
    else:
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr")).set("val", color)
    tcPr.insert(0, ln)


def table(slide, x, y, w, header_row, rows, ratios, font=15.5, header_size=13.5,
          row_h=0.48, highlight=(), align_from=1, header_fill=NAVY,
          highlight_fill=SOFT_AMBER):
    nr, nc = len(rows) + 1, len(header_row)
    shape = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w),
                                   Inches(row_h * nr))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    tot = sum(ratios)
    for i, r in enumerate(ratios):
        tbl.columns[i].width = Inches(w * r / tot)
    for ri in range(nr):
        tbl.rows[ri].height = Inches(row_h + (0.02 if ri == 0 else 0))
    for ci, h in enumerate(header_row):
        c = tbl.cell(0, ci)
        c.fill.solid()
        c.fill.fore_color.rgb = header_fill
        for edge in ("L", "R", "T", "B"):
            _border(c, edge, None)
        c.margin_left = Inches(0.10)
        c.margin_right = Inches(0.08)
        c.margin_top = Inches(0.03)
        c.margin_bottom = Inches(0.03)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci < align_from else PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name = SANS
        r.font.size = Pt(header_size)
        r.font.bold = True
        r.font.color.rgb = WHITE
    for ri, row in enumerate(rows, 1):
        hl = (ri - 1) in highlight
        for ci, val in enumerate(row):
            c = tbl.cell(ri, ci)
            c.fill.solid()
            if hl:
                c.fill.fore_color.rgb = highlight_fill
            else:
                c.fill.fore_color.rgb = WHITE if ri % 2 == 1 else ROW_ALT
            _border(c, "B", C_BORDER, 0.8)
            _border(c, "T", None)
            _border(c, "L", None)
            _border(c, "R", None)
            c.margin_left = Inches(0.10)
            c.margin_right = Inches(0.08)
            c.margin_top = Inches(0.02)
            c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci < align_from else PP_ALIGN.CENTER
            p.line_spacing = 1.0
            rich(p, str(val), size=font, color=INK if not hl else INK, bold=hl)
    return tbl


def fit_image(slide, name, x, y, maxw, maxh):
    path = os.path.join(FIG, name)
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = maxw
    h = w / ar
    if h > maxh:
        h = maxh
        w = h * ar
    left = x + (maxw - w) / 2
    top = y + (maxh - h) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))
    return left, top, w, h


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# =========================================================================== 01 bìa
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
# decorative shapes
circ = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(9.1), Inches(-1.5), Inches(5.4), Inches(5.4))
circ.fill.solid(); circ.fill.fore_color.rgb = NAVY_SOFT
circ.line.fill.background(); circ.shadow.inherit = False
rect(s, 0, 0, 0.16, 7.5, fill=ACCENT)
tx(s, 9.25, 0.9, 3.4, 2.3, "04", size=150, color=NAVY_FAINT, font=TITLE_FONT,
   bold=True, align=PP_ALIGN.RIGHT, spacing=0.85)
tx(s, 0.85, 0.48, 11.5, 0.3,
   "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN · ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH",
   size=11.5, color=LIGHT_TEXT, bold=True, spc=70)
pill(s, 0.85, 1.12, "BÁO CÁO ĐỒ ÁN CUỐI KỲ · NT521 – LẬP TRÌNH AN TOÀN",
     fill=NAVY_SOFT, color=TEAL_LIGHT, size=11.5, h=0.38)
tx(s, 0.85, 1.72, 10.6, 1.72, "Tái hiện và mở rộng\nExploitGen", size=50, color=WHITE,
   font=TITLE_FONT, bold=True, spacing=0.98)
rect(s, 0.85, 3.48, 1.45, 0.075, fill=TEAL_LIGHT)
tx(s, 0.85, 3.72, 9.4, 0.82,
   "Sinh mã khai thác từ mô tả tự nhiên bằng CodeBERT và template canonicalization",
   size=20, color=LIGHT_TEXT, spacing=1.2)
tx(s, 0.85, 4.58, 10.5, 0.34,
   "Yang, Zhou, Chen, Zhang, Han, Chen · Journal of Systems and Software 197 (2023) 111577",
   size=12.5, color=LIGHT_TEXT, italic=True)
tx(s, 0.85, 5.22, 4.0, 0.26, "NHÓM THỰC HIỆN", size=10.5, color=TEAL_LIGHT,
   bold=True, spc=120)
members = [("Nguyễn Hoàng Long", "24521005"), ("Lâm Tú Lan", "24520943"),
           ("Nguyễn Lê Thành Nam", "24521113"), ("Dương Phạm Trần Nguyên", "24521175")]
for i, (nm, mid) in enumerate(members):
    col, row = i % 2, i // 2
    x = 0.85 + col * 3.55
    y = 5.48 + row * 0.64
    tx(s, x, y, 3.3, 0.28, nm, size=15.5, color=WHITE, bold=True)
    tx(s, x, y + 0.27, 3.3, 0.24, mid, size=11.5, color=LIGHT_TEXT)
tx(s, 8.35, 5.22, 4.1, 0.26, "GIẢNG VIÊN HƯỚNG DẪN", size=10.5, color=TEAL_LIGHT,
   bold=True, spc=120)
tx(s, 8.35, 5.55, 4.3, 0.42, "TS. Phan Thế Duy", size=20, color=WHITE,
   font=TITLE_FONT, bold=True)
tx(s, 0.85, 6.92, 8.0, 0.28, "TP. Hồ Chí Minh · tháng 12 năm 2026", size=12,
   color=LIGHT_TEXT)
note(s, "Kính chào thầy và các bạn. Nhóm 04 trình bày việc tái hiện và mở rộng ExploitGen — "
        "sinh mã khai thác dựa trên CodeBERT với template augmentation, công bố trên JSS năm 2023. "
        "Bài nói khoảng 11 phút: đặt vấn đề, phương pháp, kết quả RQ1 và độ tin cậy, phân tích lỗi, "
        "ba hướng mở rộng, demo, rồi hạn chế và kết luận. Nhóm cũng nêu thẳng phần chưa làm được "
        "là RQ4–RQ6 và phần ngữ nghĩa của RQ2.")

# =========================================================================== 02 vấn đề
s = page("Đặt vấn đề", "Mô tả thì gần, nhưng mã khai thác thì ở rất xa.", 2,
         "Ví dụ lấy từ data/python/test.csv, mẫu 0.")
items = [
    ("01", "Định danh cụ thể",
     "Mô tả chứa tên hàm, chuỗi byte, số cổng, đường dẫn — những thứ mô hình phải đoán đúng."),
    ("02", "Cú pháp chặt",
     "Assembly và Python không tha lỗi: thiếu một dấu ngoặc là mã không chạy, dù ý đúng."),
    ("03", "Nhiều cách viết",
     "Cùng một hành vi có vô số cách đặt tên; so khớp bề mặt rất dễ thưởng cho cái sai."),
]
for i, (num, head, body) in enumerate(items):
    y = 1.92 + i * 1.52
    card(s, M, y, 6.05, 1.34)
    badge(s, M + 0.22, y + 0.22, 0.46, num, fill=ACCENT, size=13)
    tx(s, M + 0.86, y + 0.17, 4.95, 0.36, head, size=20, color=INK, bold=True)
    tx(s, M + 0.86, y + 0.58, 4.95, 0.68, body, size=16.5, color=BODY, spacing=1.18)
code_panel(s, 7.05, 1.92, 5.58, 2.95,
           "raw_nl\n"
           "  initialize bad_chars to the string\n"
           "  '\\x0a\\x00\\x0d'\n\n"
           "raw_code\n"
           "  bad_chars = '\\x0a\\x00\\x0d'",
           size=15.5, label="Ví dụ thật · Python test, mẫu 0")
card(s, 7.05, 5.12, 5.58, 1.62, fill=SOFT_TEAL, line=None)
tx(s, 7.32, 5.35, 5.05, 1.2,
   "Mô hình phải sinh đúng cả **cấu trúc** lẫn **định danh** — hai việc rất khác nhau.",
   size=18, color=INK, spacing=1.2)
note(s, "Vấn đề cốt lõi không phải là mô hình không biết viết mã, mà là mô tả tự nhiên chứa định danh "
        "cụ thể trong khi mã phải đúng cú pháp. Ví dụ trên slide: mô tả nói về chuỗi byte, mã phải viết "
        "đúng chuỗi đó. Cùng một hành vi lại có nhiều cách đặt tên, nên so khớp bề mặt dễ đánh giá sai.")

# =========================================================================== 03 phương pháp
s = page("Phương pháp", "Chuẩn hóa cả hai phía về cùng một khuôn, rồi khôi phục sau.", 3,
         "Ví dụ trích từ bài báo [1], Mục 3.1; cơ chế này được nhóm dùng trong OurCanonical.")
code_panel(s, M, 1.92, 11.93, 2.42,
           "raw_nl     define the function find_valid_xor_byte with input parameters bytes and bad_chars\n"
           "temp_nl    define function var0 with input parameters bytes and var1\n\n"
           "raw_code   def find_valid_xor_byte(bytes, bad_chars):\n"
           "temp_code  def var0 (bytes, var1):\n"
           "slot_map   find_valid_xor_byte → var0      bad_chars → var1",
           size=14.2)
steps = [
    ("01", "Canonicalize", "Thay định danh bằng `varN`, giữ nguyên cấu trúc hành vi của mã."),
    ("02", "Học cấu trúc", "Mô hình chỉ cần sinh đúng khung, không phải đoán tên biến tự do."),
    ("03", "Decanonicalize", "Điền lại định danh gốc từ `slot_map` sau khi mô hình sinh xong."),
]
for i, (num, head, body) in enumerate(steps):
    x = M + i * 4.03
    card(s, x, 4.6, 3.75, 1.72)
    badge(s, x + 0.22, 4.82, 0.42, num, fill=ACCENT, size=12)
    tx(s, x + 0.78, 4.78, 2.8, 0.34, head, size=18.5, color=INK, bold=True)
    tx(s, x + 0.78, 5.2, 2.8, 0.95, body, size=15.2, color=BODY, spacing=1.2)
tx(s, M, 6.52, 11.9, 0.36,
   "Nhờ vậy, không gian đầu ra thu hẹp còn “khung hành vi”; phần định danh do dữ liệu quyết định.",
   size=16, color=MUTED, italic=True)
note(s, "Ví dụ này lấy nguyên từ bài báo: mô tả định nghĩa hàm find_valid_xor_byte với hai tham số bytes "
        "và bad_chars; Template Parser thay tên hàm và tham số bằng var0, var1 ở cả mô tả lẫn mã, "
        "slot map lưu ánh xạ để khôi phục. Nhóm dùng đúng cơ chế này trong OurCanonical, kiểm chứng "
        "lại trên data/python/test.csv. Điểm yếu là phụ thuộc chất lượng parser và slot map.")

# =========================================================================== 04 kiến trúc tổng quan
s = page("Kiến trúc · tổng quan", "Từ mô tả đến mã: tiền xử lý, mô hình, rồi hậu xử lý.", 4,
         "Hình trích nguyên từ bài báo [1]: Fig. 2 — Framework of ExploitGen (trang 4).")
fit_image(s, "paper_fig2_framework.png", 0.45, 1.82, 8.55, 4.35)
tx(s, 0.45, 6.28, 8.55, 0.28,
   "Fig. 2 — Framework of ExploitGen. Yang et al., Journal of Systems and Software 197 (2023) 111577.",
   size=11, color=MUTED, italic=True)
tx(s, 0.45, 6.62, 8.55, 0.3,
   "Nhóm giữ nguyên kiến trúc khi tái hiện RQ1; chỉ sửa ba chỗ hard-code CUDA để chạy CPU.",
   size=15, color=BODY)
notes_arch = [
    ("a · Tiền xử lý", "Template Parse tách cặp <NL, CODE> thành Temp-Code, Raw-NL và Temp-NL."),
    ("b · Mô hình", "Hai encoder CodeBERT, semantic attention, fusion, residual và decoder sinh Temp-Code."),
    ("c · Ứng dụng", "Beam Search sinh Temp-Code, rồi khôi phục Raw-Code nhờ Slot-map."),
]
for i, (head, body) in enumerate(notes_arch):
    y = 1.9 + i * 1.62
    card(s, 9.28, y, 3.35, 1.46, fill=WHITE)
    badge(s, 9.45, y + 0.18, 0.38, str(i + 1), fill=ACCENT, size=12)
    tx(s, 9.95, y + 0.15, 2.55, 0.32, head, size=17, color=INK, bold=True)
    tx(s, 9.45, y + 0.56, 3.0, 0.85, body, size=14.2, color=BODY, spacing=1.16)
note(s, "Đây là Fig. 2 trong bài báo gốc, nhóm trích nguyên từ PDF. Hình cho thấy trọn quy trình: "
        "phần a tiền xử lý cặp NL và mã thành Temp-Code, Raw-NL, Temp-NL; phần b là mô hình với hai "
        "encoder CodeBERT, semantic attention, fusion, residual và decoder; phần c là lúc suy luận: "
        "beam search sinh Temp-Code rồi khôi phục Raw-Code nhờ slot map. Nhóm giữ nguyên kiến trúc, "
        "chỉ sửa ba chỗ hard-code CUDA để chạy trên CPU.")

# =========================================================================== 05 kiến trúc chi tiết
s = page("Kiến trúc · chi tiết", "Hai encoder CodeBERT, attention 12 lớp, fusion và residual.", 5,
         "Hình trích nguyên từ bài báo [1]: Fig. 5 — Framework of our proposed approach ExploitGen (trang 5).")
fit_image(s, "paper_fig5_model.png", 0.45, 1.78, 7.55, 4.85)
tx(s, 0.45, 6.66, 7.55, 0.28,
   "Fig. 5 — Framework of our proposed approach ExploitGen (Yang et al., JSS 197, 2023).",
   size=10.5, color=MUTED, italic=True)
notes_model = [
    ("Hai encoder", "Raw Encoder P(X) và Temp Encoder P(X') khởi tạo từ CodeBERT, không chia sẻ trọng số."),
    ("Semantic attention", "Lấy hidden state của cả 12 lớp (C1…C12), gán trọng số αᵢ rồi tổng hợp."),
    ("Fusion", "Kết hợp biểu diễn raw và template theo concat / diff / product (G1, G2, G3)."),
    ("Residual + decoder", "Cộng biểu diễn raw trước decoder; beam search sinh Temp-Code. Residual hard-code trong model.py."),
]
for i, (head, body) in enumerate(notes_model):
    y = 1.88 + i * 1.24
    card(s, 8.32, y, 4.31, 1.12, fill=WHITE)
    badge(s, 8.48, y + 0.18, 0.36, str(i + 1), fill=ACCENT, size=11.5)
    tx(s, 8.94, y + 0.12, 3.55, 0.3, head, size=16.5, color=INK, bold=True)
    tx(s, 8.48, y + 0.45, 3.98, 0.64, body, size=12.8, color=BODY, spacing=1.1)
note(s, "Fig. 5 trong bài báo gốc mô tả chi tiết mô hình. Có hai encoder cùng khởi tạo từ CodeBERT nhưng "
        "không chia sẻ trọng số: Raw Encoder mã hóa mô tả gốc, Temp Encoder mã hóa mô tả template. "
        "Semantic attention lấy hidden state của cả 12 lớp, học trọng số cho từng lớp rồi tổng hợp. "
        "Fusion kết hợp hai biểu diễn theo concat/diff/product; residual cộng biểu diễn raw trước decoder. "
        "Decoder sinh Temp-Code bằng beam search. Trong mã nguồn gốc, residual bị hard-code và "
        "script cố định layer_attention=fusion=l2_norm=True nên chưa thể chạy ablation RQ5 "
        "(SEM/FUS) — đây là lý do kỹ thuật nhóm đã nêu.")

# =========================================================================== 06 ví dụ input → output
s = page("Ví dụ", "Một mô tả tiếng Anh → một dòng mã Python hoàn chỉnh.", 6,
         "Ví dụ thật từ ExploitGen/data/python/test.csv (mẫu 42); mã sinh ra khớp raw_code sau chuẩn hóa token.",
         title_size=28)
card(s, M, 1.88, 5.65, 2.35, fill=SOFT_BLUE, line=None)
tx(s, M + 0.28, 2.05, 5.1, 0.3, "ĐẦU VÀO · MÔ TẢ NGÔN NGỮ TỰ NHIÊN", size=11.5,
   color=ACCENT, bold=True, spc=60)
tx(s, M + 0.28, 2.48, 5.1, 1.05,
   "“cast the string hopcode to integer base 16 and save it into the variable Dec_hopcode”",
   size=19, color=INK, italic=True, spacing=1.22)
tx(s, M + 0.28, 3.58, 5.1, 0.55,
   "Tiếng Việt: ép chuỗi `hopcode` sang số nguyên hệ 16, lưu vào biến `Dec_hopcode`.",
   size=14.5, color=BODY, spacing=1.15)
tx(s, 6.47, 2.52, 0.55, 0.7, "→", size=38, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
card(s, 7.12, 1.88, 5.51, 2.35, fill=SOFT_TEAL, line=None)
tx(s, 7.4, 2.05, 4.95, 0.3, "ĐẦU RA · MÃ PYTHON SINH RA", size=11.5,
   color=ACCENT, bold=True, spc=60)
tx(s, 7.4, 2.62, 4.95, 0.7, "`Dec_hopcode = int(hopcode, 16)`", size=23,
   color=INK, bold=True)
tx(s, 7.4, 3.42, 4.95, 0.6, "Khớp `raw_code` của mẫu 42 sau chuẩn hóa token.", size=14.5,
   color=BODY, spacing=1.15)
card(s, M, 4.5, 11.93, 1.95, fill=WHITE)
tx(s, M + 0.25, 4.65, 11.4, 0.3, "BÊN TRONG MODEL · 3 BƯỚC", size=11.5,
   color=ACCENT, bold=True, spc=60)
inner_steps = [
    ("1 · Canonical hóa", "Ẩn tên định danh: `Dec_hopcode` → `var0`\nslot_map: `Dec_hopcode → var0`"),
    ("2 · Sinh mã", "Model nhận `raw_nl` + `temp_nl`\nvà sinh Temp-Code:\n`var0 = int ( hopcode , 16 )`"),
    ("3 · Khôi phục tên", "Điền lại tên từ `slot_map`:\n`Dec_hopcode = int ( hopcode , 16 )`"),
]
for i, (head, body) in enumerate(inner_steps):
    x = M + 0.25 + i * 3.88
    tx(s, x, 5.02, 3.62, 0.3, head, size=15.2, color=INK, bold=True)
    tx(s, x, 5.4, 3.62, 0.9, body, size=13.4, color=BODY, spacing=1.18)
tx(s, M, 6.55, 11.9, 0.34,
   "Điểm cốt lõi: model không phải đoán tên biến — tên `Dec_hopcode` được giữ trong slot_map và khôi phục sau.",
   size=14.5, color=MUTED, italic=True)
note(s, "Ví dụ thật từ test.csv của Python, mẫu 42. Đầu vào là câu mô tả tiếng Anh; model nhận raw_nl và "
        "temp_nl, sinh Temp-Code 'var0 = int ( hopcode , 16 )', rồi decanonicalize từ slot_map "
        "{Dec_hopcode: var0} thành 'Dec_hopcode = int(hopcode, 16)' — trùng mã tham chiếu sau chuẩn hóa token. Nhóm đã chạy "
        "app.py --smoke_nl với đúng câu này và nhận kết quả trên; đây cũng là mẫu nên dùng khi demo.")

# =========================================================================== 07 việc đã làm
s = page("Đã làm được", "Nhóm đã tái hiện, huấn luyện, kiểm định và mở rộng ExploitGen.", 7,
         "Chi tiết ở Chương 3–5 của báo cáo; mọi số liệu đều có tệp nguồn trong ExploitGen/result/.",
         title_size=28)
done_items = [
    ("01", "Tái hiện & huấn luyện",
     "Tính lại BLEU-4/ROUGE-W/EM cho 6 baseline + ExploitGen theo protocol Paper Table 4; tự huấn luyện checkpoint riêng cho cả hai ngôn ngữ."),
    ("02", "Đánh giá & kiểm định",
     "Kiểm định Wilcoxon (17/18 test chính đạt p < 0,05 sau Holm, khớp Paper Table 6), phân tích lỗi, kiểm tra cú pháp tự động và phân tích ảnh hưởng độ dài."),
    ("03", "Mở rộng",
     "Bộ 30 CVE 2024–2026 và đánh giá domain shift; benchmark LLM zero-shot; validator hai lớp cho Python/Assembly."),
    ("04", "Demo",
     "Ứng dụng Streamlit 6 tab chạy CPU, sinh mã thật từ checkpoint."),
]
for i, (num, head, body) in enumerate(done_items):
    y = 1.95 + i * 1.18
    tx(s, M, y, 0.65, 0.42, num, size=21, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, M + 0.7, y - 0.04, 11.0, 0.38, head, size=19.5, color=INK, bold=True)
    tx(s, M + 0.7, y + 0.38, 11.0, 0.62, body, size=15.5, color=BODY, spacing=1.16)
note(s, "Slide này tóm gọn các việc nhóm đã làm thành bốn nhóm: tái hiện và huấn luyện; đánh giá và "
        "kiểm định (Wilcoxon, phân tích lỗi, kiểm tra cú pháp, độ dài); mở rộng (bộ CVE 2024–2026, "
        "benchmark LLM, validator); và demo Streamlit chạy CPU. Chi tiết nằm trong Chương 3–5 của báo cáo.")

# =========================================================================== 08 Assembly
s = page("Kết quả · Assembly", "Đứng nhì về BLEU và ROUGE, nhưng chỉ thứ ba về EM.", 8,
         "Baseline tính lại từ post_result theo protocol Paper Table 4 (BLEU-4 khớp Table 4; riêng CodeGPT lệch nhỏ). Dòng cuối: checkpoint nhóm.",
         title_size=28)
asm_rows = [["Seq2Seq", "64,60", "56,24", "32,13"],
            ["Transformer", "70,33", "59,43", "38,03"],
            ["CodeBERT", "81,55", "67,35", "51,80"],
            ["CodeGPT", "77,02", "66,51", "48,20"],
            ["CodeGPT_Adapted", "80,70", "68,61", "61,31"],
            ["DualSC", "75,76", "64,70", "50,16"],
            ["ExploitGen (tính lại)", "88,70", "74,25", "66,89"],
            ["**ExploitGen (nhóm)**", "**84,01**", "**70,54**", "**55,08**"]]
table(s, M, 1.9, 8.0, ["Mô hình", "BLEU-4", "ROUGE-W", "EM"], asm_rows,
      [2.95, 1.12, 1.18, 0.95], font=15.2, header_size=13.2, row_h=0.47, highlight=(7,))
highlights = [("#2", "BLEU-4 · 84,01", "sau ExploitGen paper 88,70; delta −4,69"),
              ("#2", "ROUGE-W · 70,54", "sau ExploitGen paper 74,25"),
              ("#3", "EM · 55,08", "sau 66,89 và CodeGPT_Adapted 61,31")]
for i, (rank, head, sub) in enumerate(highlights):
    y = 1.9 + i * 1.38
    card(s, 8.98, y, 3.65, 1.24, fill=[SOFT_TEAL, SOFT_TEAL, SOFT_AMBER][i], line=None)
    tx(s, 9.16, y + 0.14, 0.82, 0.52, rank, size=25, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, 9.98, y + 0.12, 2.5, 0.32, head, size=16.5, color=INK, bold=True)
    tx(s, 9.98, y + 0.48, 2.48, 0.7, sub, size=13.2, color=BODY, spacing=1.08)
tx(s, 8.98, 6.0, 3.65, 0.85,
   "Vượt 6 baseline còn lại ở BLEU/ROUGE, nhưng **không** vượt CodeGPT_Adapted ở EM.",
   size=14.2, color=BODY, spacing=1.12)
note(s, "Trên Assembly, mô hình nhóm đạt 84,01 BLEU-4, 70,54 ROUGE-W và 55,08 EM: nhì ở BLEU/ROUGE "
        "sau ExploitGen của bài báo (88,70 / 74,25), nhưng EM chỉ thứ ba sau 66,89 và 61,31. "
        "Delta so với ExploitGen paper là −4,69 / −3,71 / −11,81. Baseline được tính lại từ post_result "
        "theo đúng protocol Paper Table 4, cả ba độ đo khớp Table 4 ở mức làm tròn (riêng CodeGPT lệch "
        "BLEU nhỏ). Đây là điểm nhóm đã sửa so với kết luận sơ bộ trước đây — không phải cứ thêm ngữ cảnh là EM tăng.")

# =========================================================================== 09 Python
s = page("Kết quả · Python", "Xếp thứ tư ở cả ba độ đo — thấp hơn ExploitGen paper.", 9,
         "Baseline tính lại từ post_result theo protocol Paper Table 4 (BLEU-4 khớp Table 4; riêng CodeGPT lệch nhỏ). EM token 55,20% (22/375 TokenizeFail).",
         title_size=28)
py_rows = [["Seq2Seq", "69,92", "60,13", "37,33"],
           ["Transformer", "75,22", "63,11", "41,07"],
           ["CodeBERT", "87,93", "72,79", "59,47"],
           ["CodeGPT", "79,99", "67,19", "48,80"],
           ["CodeGPT_Adapted", "86,62", "71,52", "62,67"],
           ["DualSC", "80,28", "67,16", "53,87"],
           ["ExploitGen (tính lại)", "91,27", "75,68", "70,93"],
           ["**ExploitGen (nhóm)**", "**82,06**", "**70,69**", "**54,67**"]]
table(s, M, 1.9, 8.0, ["Mô hình", "BLEU-4", "ROUGE-W", "EM"], py_rows,
      [2.95, 1.12, 1.18, 0.95], font=15.2, header_size=13.2, row_h=0.47, highlight=(7,))
highlights = [("#4", "BLEU-4 · 82,06", "sau ExploitGen 91,27, CodeBERT 87,93, CodeGPT_Adapted 86,62"),
              ("#4", "ROUGE-W · 70,69", "sau ExploitGen, CodeBERT, CodeGPT_Adapted"),
              ("#4", "EM · 54,67", "sau ExploitGen, CodeGPT_Adapted, CodeBERT")]
for i, (rank, head, sub) in enumerate(highlights):
    y = 1.9 + i * 1.38
    card(s, 8.98, y, 3.65, 1.24, fill=[SOFT_BLUE, SOFT_AMBER, SOFT_AMBER][i], line=None)
    tx(s, 9.16, y + 0.14, 0.82, 0.52, rank, size=25, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, 9.98, y + 0.12, 2.5, 0.32, head, size=16.5, color=INK, bold=True)
    tx(s, 9.98, y + 0.48, 2.48, 0.7, sub, size=12.8, color=BODY, spacing=1.06)
tx(s, 8.98, 6.0, 3.65, 0.9,
   "Thấp hơn paper; khác biệt huấn luyện có thể góp phần: `codebert-base` thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage, lr/batch khác.",
   size=12.4, color=BODY, spacing=1.08)
note(s, "Trên Python, mô hình nhóm đạt 82,06 BLEU-4, 70,69 ROUGE-W và 54,67 EM, xếp thứ tư ở cả ba "
        "độ đo, sau ExploitGen của bài báo (91,27 / 75,68 / 70,93), CodeBERT (87,93 / 72,79 / 59,47) và "
        "CodeGPT_Adapted (86,62 / 71,52 / 62,67). Delta so với ExploitGen paper là −9,21 / −4,99 / −16,26. "
        "Mức thấp hơn có thể liên quan tới khác biệt huấn luyện: dùng microsoft/codebert-base thay vì "
        "FG-CodeBERT, không có DAPT/TAPT/two-stage, lr 5e-5/batch 16 thay vì 4e-5/batch 32 (chưa ablation "
        "riêng từng yếu tố). Baseline được tính lại từ post_result theo đúng protocol Paper Table 4 nên "
        "BLEU-4 so sánh trực tiếp được với paper.")

# =========================================================================== 10 độ tin cậy
s = page("Độ tin cậy", "Số của nhóm thấp hơn paper — và có thể do đâu.", 10,
         "Delta so với ExploitGen của paper (protocol Paper Table 4); Wilcoxon chạy lại bằng wilcoxon_rq1.py khớp Paper Table 6.")
delta = [["Assembly", "−4,69", "−3,71", "−11,81"],
         ["Python", "−9,21", "−4,99", "−16,26"]]
table(s, M, 1.9, 7.35, ["Self − ExploitGen (paper)", "BLEU-4", "ROUGE-W", "EM"], delta,
      [3.05, 1.2, 1.25, 1.0], font=17, header_size=13.5, row_h=0.62)
tx(s, M, 4.12, 7.35, 1.2,
   "Khoảng cách lớn nhất ở EM Python (−16,26) và EM Assembly (−11,81). "
   "Baseline khớp Paper Table 4 ở mức làm tròn (riêng CodeGPT lệch nhỏ), nên delta so trực tiếp với ExploitGen của paper.",
   size=15.2, color=BODY, spacing=1.2)
card(s, M, 5.38, 7.35, 1.38, fill=SOFT_TEAL, line=None)
tx(s, M + 0.25, 5.52, 6.85, 1.12,
   "Wilcoxon (`wilcoxon_rq1.py`) khớp Paper Table 6 cả ba độ đo; 17/18 test chính đạt p < 0,05 sau Holm (1 ô ASM–CodeGPT_Adapted–EM p = 0,0527).",
   size=14.0, color=INK, spacing=1.15)
reasons = [
    ("01", "Khác biệt huấn luyện",
     "Dùng `codebert-base` thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage; lr 5e-5/batch 16 vs 4e-5/32 (khác biệt, chưa ablation)."),
    ("02", "Train một lần",
     "Colab T4, early-stop sau 3 lần eval; không có log loss để đối chiếu hội tụ."),
    ("03", "Giới hạn 64 token",
     "44,6% mẫu Assembly sai, chủ yếu thiếu/thừa lệnh và sai thanh ghi; tokenizer đã pin đúng."),
]
for i, (num, head, body) in enumerate(reasons):
    y = 1.9 + i * 1.68
    card(s, 8.25, y, 4.38, 1.52)
    badge(s, 8.42, y + 0.18, 0.4, num, fill=ACCENT, size=11.5)
    tx(s, 8.94, y + 0.14, 3.5, 0.32, head, size=16.5, color=INK, bold=True)
    tx(s, 8.94, y + 0.52, 3.5, 0.9, body, size=13.6, color=BODY, spacing=1.12)
note(s, "Slide này trả lời trước câu hỏi vì sao self thấp hơn paper. Delta tính so với ExploitGen của "
        "paper; cả ba độ đo baseline khớp Paper Table 4 ở mức làm tròn (riêng dòng CodeGPT lệch BLEU nhỏ) nên chênh lệch chủ yếu đến từ checkpoint tự huấn "
        "luyện: base model khác, không có DAPT/TAPT/two-stage, lr/batch khác, train một lần, early-stop, "
        "cắt 64 token (đây là các giả thuyết chưa ablation riêng từng yếu tố). Kiểm định Wilcoxon paired "
        "được chạy lại bằng wilcoxon_rq1.py (18 test chính + 18 test self, hiệu chỉnh Holm): p-value cả "
        "ba độ đo khớp Paper Table 6 ở mức làm tròn (Python CodeGPT_Adapted 1,80e-5 / 2,68e-5 / 4,11e-4 "
        "so với paper 1,84e-5 / 2,68e-5 / 4,11e-4; Python CodeBERT và Transformer khớp tuyệt đối; "
        "Assembly Transformer lệch nhẹ do ties/phiên bản scipy nhưng cùng mức ý nghĩa). 17/18 test chính "
        "đạt p < 0,05 sau Holm, ngoại lệ Assembly–CodeGPT_Adapted–EM p = 0,0527 (paper ghi 0,05); với "
        "self, sau Holm chỉ khác biệt có ý nghĩa so với Transformer (cả ba độ đo, hai ngôn ngữ) và "
        "Python–CodeBERT BLEU-4 (self thấp hơn).")

# =========================================================================== 11 lỗi
s = page("Phân tích lỗi", "Assembly sai cấu trúc; Python sai literal và định danh.", 11,
         "Một mẫu có thể thuộc nhiều nhóm; EM token 55,41% (ASM) và 55,20% (PY); EM pipeline 55,08% / 54,67%.",
         title_size=28)
fit_image(s, "fig_error_analysis.png", 0.45, 1.88, 7.65, 4.35)
blocks = [("Assembly · 136/305 mẫu sai",
           ["Thiếu token 27,9% · thừa token 22,8%",
            "Sai thanh ghi 19,1% · sai nhãn nhảy 9,6%",
            "Cặp phổ biến: `shellcode → port` (9), `ecx → eax` (5)"], SOFT_TEAL),
          ("Python · 168/375 mẫu sai",
           ["Sai literal 46,4% · sai định danh 42,9%",
            "Thiếu token 22,0% · thừa token 12,5%",
            "Cặp phổ biến: `b → bytes` (10), `) → \\x31` (10)"], SOFT_AMBER)]
for i, (head, lines, fillc) in enumerate(blocks):
    y = 1.88 + i * 2.42
    card(s, 8.35, y, 4.28, 2.2, fill=fillc, line=None)
    tx(s, 8.58, y + 0.18, 3.85, 0.34, head, size=17.5, color=INK, bold=True)
    tx(s, 8.58, y + 0.64, 3.85, 1.45, lines, size=14.3, color=BODY, spacing=1.32,
       space_after=4)
note(s, "Lỗi Assembly tập trung ở token cấu trúc: thiếu/thừa lệnh, sai thanh ghi, sai nhãn nhảy — hệ quả "
        "của việc cắt 64 token. Python sai literal và định danh: mô hình sinh đúng khung nhưng chọn sai "
        "chuỗi byte hay tên hàm. Chỉ cần một literal sai là EM bằng 0, nên EM thấp hơn BLEU nhiều. "
        "Python còn 22/375 snippet không parse được bằng tree-sitter (TokenizeFail) nên giữ nguyên chuỗi gốc.")

# =========================================================================== 12 RQ2 tự động
s = page("Kết quả · RQ2 (tự động)", "Cú pháp gần như đạt — nhưng chưa nói gì về ngữ nghĩa.", 12,
         "Fragment-tolerant: bọc snippet Python + chấp nhận fragment Assembly; strict: parse/assemble nguyên văn. Không human review.",
         title_size=28)
fit_image(s, "fig_rq2_syntax.png", 0.45, 1.82, 7.75, 4.6)
cards_rq2 = [
    ("93,87% · 92,79%", "ExploitGen (self) syntax-valid · Python / Assembly", SOFT_TEAL, ACCENT),
    ("76,80% · 69,84%", "strict/raw: ast.parse nguyên văn / nasm không chuẩn hóa `\\n`", SOFT_AMBER, AMBER),
    ("99,47% · 98,69%", "mã tham chiếu (raw_code) — kiểm tra sức khỏe checker", SOFT_BLUE, ACCENT),
]
for i, (big, lab, fillc, accentc) in enumerate(cards_rq2):
    y = 1.88 + i * 1.36
    card(s, 8.42, y, 4.2, 1.22, fill=fillc, line=None)
    tx(s, 8.62, y + 0.14, 3.85, 0.5, big, size=26, color=accentc, font=TITLE_FONT, bold=True)
    tx(s, 8.62, y + 0.66, 3.8, 0.5, lab, size=12.8, color=BODY, spacing=1.1)
tx(s, M, 6.52, 11.9, 0.36,
   "Metric cú pháp rất yếu: Seq2Seq Python đạt 94,13% syntax-valid nhưng BLEU-4 chỉ 69,92.",
   size=14.2, color=BODY, italic=True)
note(s, "Slide RQ2 chỉ làm phần kiểm tra cú pháp tự động, không có human review và không đánh giá "
        "ngữ nghĩa. Python ast.parse nguyên văn; nếu lỗi thì bọc snippet trong hàm async + vòng lặp, "
        "thêm pass cho khối thiếu thân. Assembly chuẩn hóa literal \\n rồi nasm -f bin, nếu chỉ lỗi "
        "nhãn chưa định nghĩa thì coi là fragment hợp lệ. Kết quả self 93,87% Python và 92,79% "
        "Assembly; strict 76,80% và 69,84%; reference 99,47%/98,69%. Đây là metric yếu: Seq2Seq "
        "Python 94,13% nhưng BLEU 69,92. Không thay thế BLEU/ROUGE/EM và không so trực tiếp Fig. 9 "
        "của bài báo.")

# =========================================================================== 13 RQ3 độ dài
s = page("Kết quả · RQ3", "Mô tả càng dài, ROUGE-W càng giảm — nhưng mẫu dài rất ít.", 13,
         "ROUGE-W từng mẫu bằng utils.eval.evaluate_single; bucket 10 token; chỉ vẽ bucket n ≥ 5; test in-domain N = 375 / 305.",
         title_size=28)
fit_image(s, "fig_rq3_length.png", 0.45, 1.82, 7.75, 4.65)
rho = [("Python · NL", "−0,439"), ("Python · mã", "−0,683"),
       ("Assembly · NL", "−0,472"), ("Assembly · mã", "−0,657")]
card(s, 8.42, 1.88, 4.2, 1.5, fill=SOFT_TEAL, line=None)
tx(s, 8.62, 1.98, 3.85, 0.32, "Spearman ρ (ExploitGen)", size=13.5, color=ACCENT_DARK, bold=True)
for i, (lab, val) in enumerate(rho):
    yy = 2.36 + i * 0.24
    tx(s, 8.62, yy, 2.5, 0.2, lab, size=11.8, color=BODY)
    tx(s, 10.95, yy, 1.45, 0.2, val, size=12.2, color=ACCENT, bold=True, align=PP_ALIGN.RIGHT)
card(s, 8.42, 3.54, 4.2, 1.3, fill=SOFT_AMBER, line=None)
tx(s, 8.62, 3.68, 3.85, 0.52, "2 · 1 · 0 · 16", size=28, color=AMBER, font=TITLE_FONT, bold=True)
tx(s, 8.62, 4.22, 3.8, 0.5, "mẫu vượt ngưỡng: PY NL / PY mã / ASM NL / ASM mã", size=12.8, color=BODY, spacing=1.1)
card(s, 8.42, 5.0, 4.2, 1.35, fill=SOFT_BLUE, line=None)
tx(s, 8.62, 5.14, 3.8, 1.08,
   "Xu hướng âm nhất quán bài báo; nhóm dài quá ít mẫu nên chỉ mô tả, không kiểm định mạnh.",
   size=13.6, color=INK, spacing=1.18)
tx(s, M, 6.52, 11.9, 0.36,
   "Ngưỡng bài báo: Python NL/mã 40 token; Assembly NL 35, mã 50. Nhóm ngắn có ROUGE-W cao hơn rõ rệt.",
   size=14.2, color=BODY, italic=True)
note(s, "RQ3 tái hiện tinh thần Fig. 10 trên test in-domain: đo độ dài bằng số token, tính ROUGE-W "
        "từng mẫu, gom bucket 10 token và tính Spearman. Tương quan đều âm: ExploitGen Python NL "
        "-0,439, Python mã -0,683, Assembly NL -0,472, Assembly mã -0,657. Nhóm ngắn có ROUGE-W cao "
        "hơn rõ rệt. Tuy nhiên test set lệch mẫu ngắn: vượt ngưỡng bài báo chỉ có 2 mẫu Python NL, "
        "1 mẫu Python mã, 0 mẫu Assembly NL và 16 mẫu Assembly mã; vì vậy kết quả chỉ mô tả, không "
        "kiểm định mạnh. Liên hệ domain shift CVE: mã CVE dài gấp ~46 lần nên mô hình giảm mạnh.")

# =========================================================================== 14 phát hiện
s = page("Tái lập", "Bốn phát hiện kỹ thuật chính — và cách nhóm xử lý.", 14,
         "Chi tiết ở Bảng 3.9 của báo cáo; các sửa đổi đã commit vào kho mã.", title_size=28)
findings = [
    ("01", "Hard-code CUDA",
     "Ba chỗ gọi `torch.cuda` trong model.py khiến máy CPU không chạy được.",
     "Sửa theo device của encoder; beam search và demo chạy CPU."),
    ("02", "Tokenizer lệch phiên bản",
     "`code_tokenize` 0.2.1 + `tree_sitter` 0.26.0 → fallback âm thầm.",
     "Pin `tree-sitter` 0.21.3 + grammar v0.21.0; đếm TokenizeFail; self Python 82,06/70,69/54,67."),
    ("03", "Thiếu loader, sai thứ tự metric",
     "Repo gốc thiếu `utils/__init__.py`; model.py gọi `evaluate_list` ngược chiều.",
     "Viết lại loader, train CLI, `decanonicalize_batch.py`; sửa `evaluate_list(hyp, ref)`."),
    ("04", "Chặn ablation",
     "Residual viết cứng; script cố định các cờ kiến trúc.",
     "Ghi nhận giới hạn; đề xuất cờ `--no_*` cho hướng phát triển."),
]
for i, (num, head, prob, fix) in enumerate(findings):
    x = M + (i % 2) * 6.02
    y = 1.88 + (i // 2) * 2.48
    card(s, x, y, 5.91, 2.26)
    badge(s, x + 0.22, y + 0.2, 0.42, num, fill=ACCENT, size=12)
    tx(s, x + 0.78, y + 0.16, 4.95, 0.36, head, size=18.5, color=INK, bold=True)
    tx(s, x + 0.78, y + 0.6, 4.95, 0.7, prob, size=14.8, color=BODY, spacing=1.15)
    tx(s, x + 0.78, y + 1.3, 4.95, 0.85, "→ " + fix, size=14.8, color=ACCENT_DARK,
       spacing=1.15, bold=False)
note(s, "Bốn phát hiện khi tái lập. Một: model.py hard-code CUDA ba chỗ. Hai: xung đột tokenizer làm "
        "clean_code_python fallback âm thầm, đã pin đúng bộ và đếm TokenizeFail. Ba: thiếu loader, "
        "evaluate_list gọi ngược chiều, chưa có script decanonicalize batch. Bốn: residual hard-code "
        "và script cố định cờ kiến trúc nên không thể tạo biến thể ablation — lý do kỹ thuật của "
        "việc chưa làm RQ4–RQ6.")

# =========================================================================== 12 divider
s = prs.slides.add_slide(BLANK)
set_bg(s, NAVY)
rect(s, 0, 0, 0.16, 7.5, fill=ACCENT)
tx(s, 0.45, 0.7, 4.2, 4.2, "02", size=200, color=NAVY_FAINT, font=TITLE_FONT, bold=True,
   spacing=0.8)
pill(s, 5.25, 1.75, "PHẦN HAI", fill=NAVY_SOFT, color=TEAL_LIGHT, size=12, h=0.4)
tx(s, 5.25, 2.32, 7.4, 1.45, "Ba hướng mở rộng\nngoài bài báo", size=38, color=WHITE,
   font=TITLE_FONT, bold=True, spacing=1.0)
tx(s, 5.25, 3.98, 7.1, 0.75,
   "Dữ liệu CVE mới 2024–2026 · baseline LLM zero-shot · validator cú pháp và sandbox",
   size=19, color=LIGHT_TEXT, spacing=1.25)
# three chips
chips = [("Dữ liệu CVE 2024–2026", 2.55), ("LLM zero-shot", 2.05), ("Validator & sandbox", 2.35)]
cx = 5.25
for c, cw in chips:
    pill(s, cx, 5.02, c, fill=NAVY_SOFT, color=WHITE, size=13, h=0.5, w=cw)
    cx += cw + 0.15
tx(s, 5.25, 6.05, 7.2, 0.34, "Mỗi hướng đều có mã nguồn, dữ liệu và lệnh tái lập.", size=15,
   color=LIGHT_TEXT, italic=True)
footer(s, "Tiêu chí 4 — phần mở rộng ngoài phạm vi bài báo gốc.", 15, dark=True)
note(s, "Phần hai gồm ba hướng mở rộng: bộ dữ liệu CVE 2024–2026 và đánh giá ngoài miền; benchmark "
        "LLM zero-shot; và validator hai lớp. Cả ba đều có trong app demo và có lệnh tái lập.")

# =========================================================================== 16 CVE data
s = page("Hướng A · Dữ liệu", "30 PoC thật cho CVE 2024–2026, không mẫu nào quá cũ.", 16,
         "Nguồn: Exploit-DB + CVE Services API; 29/30 mẫu có mô tả CVE.", title_size=28)
stats = [("30", "PoC Python thật", 40),
         ("25/30", "thuộc năm 2025–2026", 36),
         ("5.988", "ký tự trung vị", 38),
         ("0,9776", "roundtrip similarity", 32)]
for i, (big, lab, bs) in enumerate(stats):
    stat_card(s, M + i * 3.03, 1.9, 2.84, 1.42, big, lab, big_size=bs,
              fill=[SOFT_TEAL, SOFT_BLUE, WHITE, SOFT_AMBER][i],
              accent=ACCENT if i != 3 else AMBER,
              line=None if i != 2 else BORDER)
fit_image(s, "fig_cve_stats.png", 0.45, 3.55, 11.95, 3.2)
note(s, "Hướng A thu thập 30 PoC Python thật từ Exploit-DB: 15 mẫu năm 2026, 10 mẫu 2025, 5 mẫu 2024; "
        "ngày công bố PoC từ tháng 4 đến tháng 11 năm 2026. Canonicalize thành công 30/30, roundtrip "
        "trung bình 0,9776. Độ dài mã trung vị gần 6.000 ký tự, lớn hơn hai bậc so với dữ liệu train.")

# =========================================================================== 17 domain shift
s = page("Hướng A · Ngoài miền", "PoC thật dài gấp ~46 lần — mô hình không tổng quát hóa.", 17,
         "Beam 2 · CPU · 60,1 giây cho 30 mẫu; tham chiếu raw_code; 512 token mã trung vị (test: 11).",
         title_size=28)
fit_image(s, "fig_domain_shift.png", 0.45, 1.85, 7.65, 2.95)
stats = [("512", "token mã trung vị (test: 11)"),
         ("100%", "mẫu vượt giới hạn 64 token"),
         ("0%", "EM zero-shot trên 30 CVE")]
for i, (big, lab) in enumerate(stats):
    y = 1.88 + i * 1.04
    card(s, 8.38, y, 4.25, 0.94, fill=[SOFT_TEAL, SOFT_AMBER, SOFT_ROSE][i], line=None)
    tx(s, 8.58, y + 0.16, 1.85, 0.56, big, size=30, color=ACCENT if i != 2 else ROSE,
       font=TITLE_FONT, bold=True)
    tx(s, 10.35, y + 0.18, 2.15, 0.62, lab, size=14, color=BODY, spacing=1.12)
code_panel(s, M, 5.02, 11.93, 1.3,
           "CVE-2026-59726  →  return Ruflo.Bridge 'RufRoot' Unauthenticated\n"
           "CVE-2026-87902  →  WordPress.7.0.2(Path, Travesal)",
           size=14.2, label="Ví dụ output decanonicalize")
tx(s, M, 6.5, 11.9, 0.4,
   "Mô hình “nhại” lại tên sản phẩm trong mô tả thay vì sinh thao tác khai thác; syntax-valid chỉ 40%.",
   size=15.5, color=BODY, italic=True)
note(s, "Đây là phát hiện quan trọng nhất của Hướng A. Mô tả CVE dài tương đương dữ liệu train, nhưng mã "
        "trung vị 512 token, 100% vượt giới hạn 64. Zero-shot cho EM bằng 0, BLEU gần 0, syntax-valid "
        "40%. Ví dụ output cho thấy mô hình nhại tên sản phẩm. Kết luận trung thực: không tổng quát hóa "
        "sang PoC dài; bộ dữ liệu là benchmark ngoài miền cho hướng hybrid.")

# =========================================================================== 18 LLM
s = page("Hướng B1", "Python ngắn: DeepSeek hơn cả bốn chỉ số; CVE dài: EM = 0.", 18,
         "Zero-shot, một lượt, không tool · 50/375 mẫu · LLM có nguy cơ nhiễm dữ liệu công khai.",
         title_size=28)
llm_rows = [["Python-50 · ExploitGen", "77,64", "66,29", "36,00", "76,0%"],
            ["**Python-50 · DeepSeek**", "**90,14**", "**70,44**", "**58,00**", "**80,0%**"],
            ["CVE-30 · ExploitGen", "0,00", "0,11", "0,00", "40,0%"],
            ["CVE-30 · DeepSeek", "6,64", "1,85", "0,00", "100,0%"]]
table(s, M, 1.88, 11.93, ["Tập dữ liệu / mô hình", "BLEU-4", "ROUGE-W", "EM", "Syntax-valid"],
      llm_rows, [4.55, 1.25, 1.35, 1.1, 1.6], font=16.2, header_size=14, row_h=0.62,
      highlight=(1,))
card(s, M, 5.02, 11.93, 0.86, fill=SOFT_TEAL, line=None)
tx(s, M + 0.22, 5.15, 11.5, 0.68,
   "**Python-50:** DeepSeek vượt ExploitGen ở cả bốn chỉ số: BLEU-4 90,14 vs 77,64; ROUGE-W 70,44 vs 66,29; EM 58,00 vs 36,00; syntax-valid 80% vs 76%.",
   size=15.2, color=INK, spacing=1.15)
card(s, M, 6.0, 11.93, 0.86, fill=SOFT_AMBER, line=None)
tx(s, M + 0.22, 6.13, 11.5, 0.68,
   "**CVE-30:** cả hai EM = 0; DeepSeek BLEU-4 6,64 / ROUGE-W 1,85, syntax-valid 100%, dài 1.234,8 ký tự; ExploitGen 40% (≤64 token). 22/30 ref và 7/30 prediction fallback tokenizer.",
   size=15.2, color=INK, spacing=1.15)
note(s, "Hướng B1 dùng DeepSeek V4.1 Flash zero-shot. Trên 50 mẫu Python, DeepSeek vượt ExploitGen ở "
        "cả bốn chỉ số: BLEU-4 (90,14 vs 77,64), ROUGE-W (70,44 vs 66,29), EM (58,00 vs 36,00) và "
        "syntax-valid (80% vs 76%). Trên CVE dài, cả hai EM bằng 0; DeepSeek BLEU-4 6,64 / ROUGE-W 1,85, "
        "hơn ở syntax-valid (100%) và độ dài (1.234,8 ký tự). Nhóm nêu rõ hai hạn chế: cỡ mẫu nhỏ (50/375) "
        "và nguy cơ contamination.")

# =========================================================================== 19 validator
s = page("Hướng B2", "Validator strict/raw: 23% mã Python không parse được.", 19,
         "Strict/raw: ast.parse nguyên văn · nasm không chuẩn hóa `\\n` · sandbox timeout 5 giây.",
         title_size=28)
# left stat cards
card(s, M, 1.9, 5.4, 2.0, fill=SOFT_TEAL, line=None)
tx(s, M + 0.25, 2.08, 4.9, 0.3, "PYTHON · ast.parse (strict/raw)", size=13, color=ACCENT, bold=True, spc=70)
tx(s, M + 0.25, 2.42, 3.4, 0.95, "76,8%", size=54, color=ACCENT, font=TITLE_FONT, bold=True)
tx(s, M + 3.35, 2.72, 1.9, 0.4, "288 / 375 mẫu", size=15, color=BODY)
tx(s, M + 0.25, 3.4, 4.9, 0.3, "hợp lệ cú pháp", size=14.5, color=MUTED)
card(s, M, 4.15, 5.4, 2.0, fill=SOFT_AMBER, line=None)
tx(s, M + 0.25, 4.33, 4.9, 0.3, "ASSEMBLY · nasm -f bin (strict/raw)", size=13, color=AMBER, bold=True, spc=70)
tx(s, M + 0.25, 4.67, 3.4, 0.95, "56,07%", size=54, color=AMBER, font=TITLE_FONT, bold=True)
tx(s, M + 3.35, 4.97, 1.9, 0.4, "171 / 305 mẫu", size=15, color=BODY)
tx(s, M + 0.25, 5.65, 4.9, 0.3, "hợp lệ cú pháp (fragment)", size=14.5, color=MUTED)
layers = [("Lớp 1 · Tĩnh",
           "`ast.parse` cho Python; `nasm -f bin` cho Assembly. Luôn chạy, không cần quyền."),
          ("Lớp 2 · Sandbox",
           "Subprocess cô lập, timeout 5 giây, TEMP riêng. Docker là tuỳ chọn chưa kiểm chứng.")]
for i, (head, body) in enumerate(layers):
    y = 1.9 + i * 2.15
    card(s, 6.45, y, 6.18, 2.0)
    badge(s, 6.65, y + 0.22, 0.42, str(i + 1), fill=ACCENT, size=12)
    tx(s, 7.2, y + 0.18, 5.1, 0.36, head, size=20, color=INK, bold=True)
    tx(s, 7.2, y + 0.66, 5.1, 1.1, body, size=16.2, color=BODY, spacing=1.2)
tx(s, M, 6.38, 11.9, 0.5,
   "Checker fragment-tolerant của RQ2 cho ExploitGen self 93,87% / 92,79% (strict 76,80% / 69,84%); "
   "hai bộ số phục vụ hai mục đích khác nhau.",
   size=14.4, color=BODY, spacing=1.15)
note(s, "Validator hai lớp: lớp tĩnh dùng ast.parse hoặc nasm; lớp sandbox chạy subprocess với timeout. "
        "Đây là chế độ strict/raw: Python parse nguyên văn, Assembly không chuẩn hóa literal \\n và không "
        "chấp nhận nhãn chưa định nghĩa. Kết quả: Python 76,8% hợp lệ, Assembly 56,07%. Con số Assembly "
        "thấp vì đầu ra là fragment, không phải chương trình hoàn chỉnh. Checker fragment-tolerant ở RQ2 "
        "bọc snippet Python và chấp nhận fragment Assembly cho self 93,87% / 92,79%, strict tương ứng "
        "76,80% / 69,84%. Docker có code nhưng chưa kiểm chứng runtime.")

# =========================================================================== 20 demo
s = page("Demo", "Một câu mô tả → một đoạn mã, chạy thật trên CPU.", 20,
         "Chạy: cd ExploitGen; ..\\.venv\\Scripts\\streamlit.exe run app.py · Tab 'Sinh mã' gọi checkpoint thật.",
         title_size=28)
card(s, M, 1.88, 6.15, 4.0, fill=WHITE)
tx(s, M + 0.25, 2.05, 5.65, 0.35, "Tab 1 · Sinh mã — luồng demo chính", size=20,
   color=INK, bold=True)
demo_steps = [
    "1. Chọn ngôn ngữ **Python** (hoặc Assembly), beam_size = 2.",
    "2. Nhập mô tả: `cast the string hopcode to integer base 16 and save it into the variable Dec_hopcode` — hoặc chọn mẫu 42 trong test set.",
    "3. Bấm **Sinh mã**; đợi khoảng 30 giây trên CPU.",
    "4. Xem mã canonical, mã sau khi khôi phục và đối chiếu ground truth; có thể bấm **Kiểm thử cú pháp**.",
]
tx(s, M + 0.25, 2.62, 5.65, 2.95, demo_steps, size=15.2, color=BODY, spacing=1.2,
   space_after=8)
card(s, 7.1, 1.88, 5.53, 4.0, fill=SOFT_TEAL, line=None)
tx(s, 7.38, 2.05, 5.0, 0.32, "KẾT QUẢ MONG ĐỢI", size=11.5, color=ACCENT, bold=True, spc=60)
tx(s, 7.38, 2.52, 4.95, 0.3, "Mô tả:", size=13, color=MUTED, bold=True)
tx(s, 7.38, 2.84, 4.95, 0.9,
   "“cast the string hopcode to integer base 16 and save it into the variable Dec_hopcode”",
   size=15.5, color=INK, italic=True, spacing=1.15)
tx(s, 7.38, 3.88, 4.95, 0.3, "Mã sinh ra:", size=13, color=MUTED, bold=True)
tx(s, 7.38, 4.22, 4.95, 0.45, "`Dec_hopcode = int(hopcode, 16)`", size=19,
   color=INK, bold=True)
tx(s, 7.38, 4.92, 4.95, 0.65,
   "Mã canonical: `var0 = int ( hopcode , 16 )`\nKhớp ground truth mẫu 42 (sau chuẩn hóa token).",
   size=13.5, color=BODY, spacing=1.2)
card(s, M, 6.05, 11.93, 0.78, fill=SOFT_AMBER, line=None)
tx(s, M + 0.24, 6.18, 11.45, 0.55,
   "5 tab còn lại vẫn có sẵn nếu thầy hỏi — phần demo chính chỉ cần tab Sinh mã.",
   size=14.8, color=INK)
note(s, "Demo chính chỉ chạy tab Sinh mã: chọn Python, beam_size=2, nhập câu mô tả hoặc chọn mẫu 42 "
        "trong test set, bấm Sinh mã (khoảng 30 giây trên CPU), xem mã canonical, mã sau khôi phục và "
        "ground truth; có thể bấm Kiểm thử cú pháp. Smoke test bằng app.py --smoke_nl với đúng câu này "
        "cho kết quả Dec_hopcode = int(hopcode, 16), khớp mã tham chiếu sau chuẩn hóa token. Năm tab còn lại vẫn mở "
        "được nếu thầy hỏi nhưng không cần chạy trong phần demo chính.")

# =========================================================================== 21 hạn chế
s = page("Giới hạn", "Những gì nhóm chưa làm được — và điểm mạnh.", 21,
         "Các hạn chế này được nêu ở Chương 6 của báo cáo, không chỉ nói khi bảo vệ.", title_size=28)
limits = [
    ("01", "Chưa đánh giá ngữ nghĩa",
     "Mới kiểm tra cú pháp tự động; chưa có người chấm hoặc chạy thử mã sinh ra."),
    ("02", "Chưa làm ablation",
     "Chưa tách riêng đóng góp của template, attention, fusion, pretraining hay two-stage."),
    ("03", "Chưa huấn luyện lại baseline",
     "7 dòng baseline lấy từ post_result của tác giả; mô hình nhóm dùng cấu hình khác paper."),
    ("04", "Đánh giá còn hạn chế",
     "BLEU/ROUGE/EM chỉ đo bề mặt, không đo thực thi; 1 ô Wilcoxon chưa đạt (p = 0,0527); dòng CodeGPT lệch BLEU nhỏ so với Table 4."),
    ("05", "Dữ liệu mở rộng còn nhỏ",
     "30 CVE, 1 LLM, 80 mẫu; validator mới dừng ở mức cú pháp."),
]
for i, (num, head, body) in enumerate(limits):
    x = M + (i % 2) * 6.02
    y = 1.88 + (i // 2) * 1.58
    card(s, x, y, 5.91, 1.42, fill=WHITE)
    badge(s, x + 0.22, y + 0.18, 0.4, num, fill=AMBER, size=11.5)
    tx(s, x + 0.76, y + 0.14, 4.9, 0.34, head, size=17.5, color=INK, bold=True)
    tx(s, x + 0.76, y + 0.54, 4.9, 0.78, body, size=13.8, color=BODY, spacing=1.12)
x, y = M + 6.02, 1.88 + 2 * 1.58
card(s, x, y, 5.91, 1.42, fill=SOFT_TEAL, line=None)
badge(s, x + 0.22, y + 0.18, 0.4, "★", fill=ACCENT, size=12)
tx(s, x + 0.76, y + 0.14, 4.9, 0.34, "Điểm mạnh phương pháp", size=17.5, color=ACCENT_DARK, bold=True)
tx(s, x + 0.76, y + 0.54, 4.9, 0.78,
   "Canonicalization + slot map thu hẹp không gian sinh mã; hai encoder + attention + residual tận dụng cả mô tả gốc và template.",
   size=13.4, color=BODY, spacing=1.12)
note(s, "Năm hạn chế, nói đơn giản: chưa đánh giá ngữ nghĩa (mới kiểm tra cú pháp); chưa làm ablation "
        "để tách đóng góp từng thành phần; chưa huấn luyện lại baseline; metric còn hạn chế (không đo "
        "thực thi, 1 ô Wilcoxon p = 0,0527, dòng CodeGPT lệch BLEU nhỏ); dữ liệu mở rộng còn nhỏ (30 CVE, "
        "1 LLM, 80 mẫu). Điểm mạnh: canonicalization + slot map thu hẹp không gian sinh mã; hai encoder "
        "+ attention + residual tận dụng cả mô tả gốc và template.")

# =========================================================================== 22 kết luận
s = page("Kết luận", "Ba điều nhóm mang về.", 22,
         "github.com/HLong145/NT521_project · Nhóm 04 · NT521", title_size=28)
msgs = [("01", "RQ1 tái hiện; RQ2–RQ3 bổ sung",
         "Assembly #2 BLEU/ROUGE, #3 EM; Python #4 ở cả ba độ đo (thấp hơn paper); RQ2 tự động 93,87%/92,79%; RQ3 tương quan âm."),
        ("02", "Giới hạn nằm ở dữ liệu",
         "PoC CVE dài gấp ~46 lần (token), vượt 64 token; zero-shot EM = 0."),
        ("03", "Giá trị nằm ở hệ sinh thái",
         "Bộ CVE 2024–2026, validator hai lớp, benchmark LLM, demo 6 tab.")]
for i, (num, head, body) in enumerate(msgs):
    y = 1.88 + i * 1.38
    card(s, M, y, 11.93, 1.22, fill=[SOFT_TEAL, SOFT_AMBER, SOFT_BLUE][i], line=None)
    badge(s, M + 0.25, y + 0.34, 0.52, num, fill=ACCENT, size=14)
    tx(s, M + 0.98, y + 0.16, 10.6, 0.36, head, size=20, color=INK, bold=True)
    tx(s, M + 0.98, y + 0.58, 10.6, 0.55, body, size=16.2, color=BODY, spacing=1.15)
tx(s, M, 6.14, 11.9, 0.45, "Cảm ơn thầy và các bạn đã lắng nghe.", size=24, color=INK, bold=True)
tx(s, M, 6.62, 11.9, 0.32, "Q&A — nhóm sẵn sàng nhận câu hỏi và phản biện.", size=15.5, color=MUTED)
note(s, "Ba thông điệp: một, RQ1 tái hiện có kiểm chứng (Wilcoxon 17/18 test chính đạt p < 0,05 sau Holm, "
        "1 ô Assembly–CodeGPT_Adapted–EM p = 0,0527); RQ2 tự động 93,87%/92,79% và RQ3 tương quan "
        "âm bổ sung; khác biệt huấn luyện (FG-CodeBERT, DAPT/TAPT/two-stage) có thể góp phần giải thích "
        "mức thấp hơn paper nhưng chưa ablation riêng từng yếu tố; hai, giới hạn nằm ở độ dài dữ liệu "
        "và ngữ cảnh; ba, giá trị nằm ở hệ sinh thái đi kèm. Nhóm xin cảm ơn và sẵn sàng trả lời câu "
        "hỏi — đặc biệt về RQ4–RQ6, phần ngữ nghĩa RQ2, nguồn số liệu và contamination của LLM.")

prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides))
