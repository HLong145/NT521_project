# -*- coding: utf-8 -*-
"""Bộ slide bảo vệ NT521 — thiết kế lại theo hướng học thuật, tiết chế.

Nguyên tắc: nền trắng, không thanh màu đầu slide, không sọc accent, không card bo góc,
không icon trang trí; tiêu đề là câu khẳng định; serif cho tiêu đề, sans cho nội dung.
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
OUT = os.path.join(BASE, "NT521_Nhom04_Slide.pptx")

INK = RGBColor(0x1A, 0x1A, 0x1A)
BODY = RGBColor(0x2B, 0x2B, 0x2B)
MUTED = RGBColor(0x6F, 0x6B, 0x66)
RULE = RGBColor(0xDC, 0xD6, 0xCB)
ACCENT = RGBColor(0xA6, 0x49, 0x2E)
ACCENT_SOFT = RGBColor(0xF4, 0xE9, 0xE4)
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
PAPER = RGBColor(0xF7, 0xF4, 0xEF)
FAINT = RGBColor(0xEF, 0xEB, 0xE4)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

C_RULE = "E3DED6"
C_INK = "1A1A1A"

TITLE_FONT = "Cambria"
SANS = "Calibri"
MONO = "Consolas"

SW, SH = 13.333, 7.5
M = 0.75
TOTAL = 19

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]
prs.core_properties.title = "Tái hiện và mở rộng ExploitGen"
prs.core_properties.author = "Nhóm 04 — NT521"
prs.core_properties.subject = "Báo cáo đồ án cuối kỳ NT521 - Lập trình an toàn"

TOK = re.compile(r"(\*\*.+?\*\*|`.+?`)")


# --------------------------------------------------------------------------- helpers
def rich(p, text, size=16, color=BODY, font=SANS, bold=False, italic=False):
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
            r.font.size = Pt(size * 0.92)
            r.font.bold = bold
            r.font.color.rgb = ACCENT
        else:
            r.text = part
            r.font.bold = bold
            r.font.italic = italic
            r.font.name = font
            r.font.size = Pt(size)
            r.font.color.rgb = color


def tx(slide, x, y, w, h, content, size=16, color=BODY, font=SANS, bold=False,
       align=PP_ALIGN.LEFT, spacing=1.18, anchor=MSO_ANCHOR.TOP, italic=False,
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


def kicker(slide, label):
    sq = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(M), Inches(0.52),
                                Inches(0.085), Inches(0.085))
    sq.fill.solid(); sq.fill.fore_color.rgb = ACCENT
    sq.line.fill.background(); sq.shadow.inherit = False
    tx(slide, M + 0.19, 0.45, 9.6, 0.25, label.upper(), size=9, color=MUTED,
       bold=True, spc=160)


def title(slide, text, size=26):
    tx(slide, M, 0.72, 11.9, 1.02, text, size=size, color=INK, font=TITLE_FONT,
       bold=True, spacing=1.03)


def footer(slide, source, page, total=TOTAL):
    tx(slide, M, 7.08, 10.3, 0.24, source, size=8.5, color=MUTED)
    tx(slide, 11.3, 7.08, 1.3, 0.24, f"{page:02d} / {total}", size=8.5, color=MUTED,
       align=PP_ALIGN.RIGHT)


def stat(slide, x, y, w, big, label, big_size=34):
    tx(slide, x, y, w, big_size / 72 * 1.15, big, size=big_size, color=ACCENT,
       font=TITLE_FONT, bold=True, spacing=0.95)
    tx(slide, x, y + big_size / 72 * 0.95, w, 0.52, label, size=10.5, color=MUTED,
       spacing=1.2)


def code_panel(slide, x, y, w, h, text, size=10.8, label=None):
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid(); box.fill.fore_color.rgb = PAPER
    box.line.fill.background(); box.shadow.inherit = False
    ty = y + 0.16
    if label:
        tx(slide, x + 0.24, y + 0.14, w - 0.4, 0.22, label.upper(), size=8, color=MUTED,
           bold=True, spc=120)
        ty = y + 0.44
    tb = slide.shapes.add_textbox(Inches(x + 0.24), Inches(ty), Inches(w - 0.45),
                                  Inches(h - (ty - y) - 0.12))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.32
        p.space_after = Pt(0)
        r = p.add_run(); r.text = line
        r.font.name = MONO; r.font.size = Pt(size); r.font.color.rgb = BODY


def _border(cell, edge, color=None, width=0.6):
    tcPr = cell._tc.get_or_add_tcPr()
    tag = qn("a:ln" + edge)
    for e in tcPr.findall(tag):
        tcPr.remove(e)
    ln = etree.Element(tag)
    ln.set("w", str(int(width * 12700)))
    ln.set("cap", "flat"); ln.set("cmpd", "sng"); ln.set("algn", "ctr")
    if color is None:
        etree.SubElement(ln, qn("a:noFill"))
    else:
        sf = etree.SubElement(ln, qn("a:solidFill"))
        etree.SubElement(sf, qn("a:srgbClr")).set("val", color)
    tcPr.insert(0, ln)


def table(slide, x, y, w, header, rows, ratios, font=12.5, header_size=10.5,
          row_h=0.38, highlight=(), align_from=1):
    nr, nc = len(rows) + 1, len(header)
    shape = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w),
                                   Inches(row_h * nr))
    tbl = shape.table
    tbl.first_row = False
    tbl.horz_banding = False
    tot = sum(ratios)
    for i, r in enumerate(ratios):
        tbl.columns[i].width = Inches(w * r / tot)
    for ri in range(nr):
        tbl.rows[ri].height = Inches(row_h + (0.03 if ri == 0 else 0))
    for ci, h in enumerate(header):
        c = tbl.cell(0, ci)
        c.fill.background()
        _border(c, "B", C_INK, 1.0); _border(c, "T", None)
        _border(c, "L", None); _border(c, "R", None)
        c.margin_left = Inches(0.07); c.margin_right = Inches(0.06)
        c.margin_top = Inches(0.02); c.margin_bottom = Inches(0.03)
        c.vertical_anchor = MSO_ANCHOR.BOTTOM
        p = c.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT if ci < align_from else PP_ALIGN.CENTER
        r = p.add_run(); r.text = h
        r.font.name = SANS; r.font.size = Pt(header_size); r.font.bold = True
        r.font.color.rgb = MUTED
    for ri, row in enumerate(rows, 1):
        hl = (ri - 1) in highlight
        for ci, val in enumerate(row):
            c = tbl.cell(ri, ci)
            if hl:
                c.fill.solid(); c.fill.fore_color.rgb = ACCENT_SOFT
            else:
                c.fill.background()
            _border(c, "B", C_RULE, 0.6); _border(c, "T", None)
            _border(c, "L", None); _border(c, "R", None)
            c.margin_left = Inches(0.07); c.margin_right = Inches(0.06)
            c.margin_top = Inches(0.03); c.margin_bottom = Inches(0.03)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if ci < align_from else PP_ALIGN.CENTER
            p.line_spacing = 1.0
            rich(p, str(val), size=font, color=INK, bold=hl)
    return tbl


def fit_image(slide, name, x, y, maxw, maxh):
    path = os.path.join(FIG, name)
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = maxw; h = w / ar
    if h > maxh:
        h = maxh; w = h * ar
    left = x + (maxw - w) / 2
    top = y + (maxh - h) / 2
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))
    return left, top, w, h


def note(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def page(kicker_text, title_text, page_no, source):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = WHITE
    kicker(s, kicker_text)
    title(s, title_text)
    footer(s, source, page_no)
    return s


# =========================================================================== 01 bìa
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = WHITE
tx(s, M, 0.58, 11.0, 0.28,
   "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN · ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH",
   size=9.5, color=MUTED, bold=True, spc=110)
tx(s, 9.55, 0.55, 3.0, 2.4, "04", size=150, color=FAINT, font=TITLE_FONT, bold=True,
   align=PP_ALIGN.RIGHT, spacing=0.85)
tx(s, M, 1.62, 10.0, 0.28, "BÁO CÁO ĐỒ ÁN CUỐI KỲ · NT521 – LẬP TRÌNH AN TOÀN",
   size=10.5, color=ACCENT, bold=True, spc=120)
tx(s, M, 1.98, 9.9, 1.75, "Tái hiện và mở rộng\nExploitGen", size=46, color=INK,
   font=TITLE_FONT, bold=True, spacing=1.0)
tx(s, M, 3.78, 8.7, 0.78,
   "Sinh mã khai thác từ mô tả tự nhiên bằng CodeBERT và template canonicalization",
   size=17.5, color=MUTED, spacing=1.28)
tx(s, M, 4.62, 9.4, 0.3,
   "Yang, Zhou, Chen, Zhang, Han, Chen · Journal of Systems and Software 197 (2023) 111577",
   size=10, color=MUTED, italic=True)
tx(s, M, 5.18, 3.0, 0.24, "NHÓM THỰC HIỆN", size=8.5, color=MUTED, bold=True, spc=140)
members = [("Nguyễn Hoàng Long", "24521005"), ("Lâm Tú Lan", "24520943"),
           ("Nguyễn Lê Thành Nam", "24521113"), ("Dương Phạm Trần Nguyên", "24521175")]
for i, (nm, mid) in enumerate(members):
    col, row = i % 2, i // 2
    tx(s, M + col * 3.05, 5.48 + row * 0.46, 2.95, 0.24, nm, size=11.5, color=INK, bold=True)
    tx(s, M + col * 3.05 + 2.12, 5.48 + row * 0.46, 0.85, 0.24, mid, size=9.5, color=MUTED,
       align=PP_ALIGN.RIGHT)
tx(s, 7.55, 5.18, 4.0, 0.24, "GIẢNG VIÊN HƯỚNG DẪN", size=8.5, color=MUTED, bold=True, spc=140)
tx(s, 7.55, 5.46, 4.6, 0.4, "TS. Phan Thế Duy", size=16, color=INK, font=TITLE_FONT, bold=True)
tx(s, M, 6.95, 8.0, 0.26, "TP. Hồ Chí Minh · tháng 12 năm 2026", size=9.5, color=MUTED)
note(s, "Kính chào thầy và các bạn. Nhóm 04 trình bày việc tái hiện và mở rộng ExploitGen — "
        "sinh mã khai thác dựa trên CodeBERT với template augmentation, công bố trên JSS năm 2023. "
        "Bài nói khoảng 11 phút: đặt vấn đề, phương pháp, kết quả RQ1 và độ tin cậy, phân tích lỗi, "
        "ba hướng mở rộng, demo, rồi hạn chế và kết luận. Nhóm cũng nêu thẳng phần chưa làm được "
        "là RQ2 và RQ3.")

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
    y = 1.85 + i * 1.55
    tx(s, M, y, 0.5, 0.3, num, size=11, color=ACCENT, bold=True)
    tx(s, M + 0.52, y - 0.04, 5.7, 0.32, head, size=15, color=INK, bold=True)
    tx(s, M + 0.52, y + 0.34, 5.75, 0.85, body, size=13, color=MUTED, spacing=1.3)
code_panel(s, 7.35, 1.78, 5.2, 2.75,
           "raw_nl\n"
           "  initialize bad_chars to the string\n"
           "  '\\x0a\\x00\\x0d'\n\n"
           "raw_code\n"
           "  bad_chars = '\\x0a\\x00\\x0d'",
           size=11.2)
tx(s, 7.35, 4.72, 5.2, 0.9,
   "Mô hình phải sinh đúng cả **cấu trúc** lẫn **định danh** — hai việc rất khác nhau.",
   size=12.5, color=MUTED, spacing=1.3)
note(s, "Vấn đề cốt lõi không phải là mô hình không biết viết mã, mà là mô tả tự nhiên chứa định danh "
        "cụ thể trong khi mã phải đúng cú pháp. Ví dụ trên slide: mô tả nói về chuỗi byte, mã phải viết "
        "đúng chuỗi đó. Cùng một hành vi lại có nhiều cách đặt tên, nên so khớp bề mặt dễ đánh giá sai.")

# =========================================================================== 03 phương pháp
s = page("Phương pháp", "Chuẩn hóa cả hai phía về cùng một khuôn, rồi khôi phục sau.", 3,
         "Ví dụ trích từ bài báo [1], Mục 3.1; Fig. 3: token hóa Assembly.")
code_panel(s, M, 1.72, 11.83, 2.20,
           "raw_nl    define the function find_valid_xor_byte with input parameters bytes and bad_chars\n"
           "temp_nl   define function var0 with input parameters bytes and var1\n\n"
           "raw_code  def find_valid_xor_byte(bytes, bad_chars):\n"
           "temp_code def var0 (bytes, var1):\n"
           "slot_map  find_valid_xor_byte → var0      bad_chars → var1",
           size=10.4)
steps = [
    ("01", "Canonicalize", "Thay định danh bằng `varN`, giữ nguyên cấu trúc hành vi của mã."),
    ("02", "Học cấu trúc", "Mô hình chỉ cần sinh đúng khung, không phải đoán tên biến tự do."),
    ("03", "Decanonicalize", "Điền lại định danh gốc từ `slot_map` sau khi mô hình sinh xong."),
]
for i, (num, head, body) in enumerate(steps):
    x = M + i * 4.02
    tx(s, x, 4.38, 0.5, 0.28, num, size=11, color=ACCENT, bold=True)
    tx(s, x + 0.48, 4.34, 3.2, 0.3, head, size=14, color=INK, bold=True)
    tx(s, x + 0.48, 4.71, 3.3, 0.95, body, size=12, color=MUTED, spacing=1.3)
tx(s, M, 6.09, 5.6, 0.3,
   "Nhờ vậy, không gian đầu ra thu hẹp còn “khung hành vi”; phần định danh do dữ liệu quyết định.",
   size=12, color=MUTED, italic=True)
fit_image(s, "paper_fig3_asm_example.png", 6.55, 5.85, 5.4, 0.8)
note(s, "Ví dụ này lấy nguyên từ bài báo: mô tả định nghĩa hàm find_valid_xor_byte với hai tham số bytes "
        "và bad_chars; Template Parser thay tên hàm và tham số bằng var0, var1 ở cả mô tả lẫn mã, "
        "slot map lưu ánh xạ để khôi phục. Góc dưới bên phải là Fig. 3 của bài báo: token hóa một dòng "
        "Assembly thành label và instruction. Nhóm dùng đúng cơ chế này trong OurCanonical, kiểm chứng "
        "lại trên data/python/test.csv. Điểm yếu là phụ thuộc chất lượng parser và slot map.")

# =========================================================================== 04 kiến trúc tổng quan
s = page("Kiến trúc · tổng quan", "Từ mô tả đến mã: tiền xử lý, mô hình, rồi hậu xử lý.", 4,
         "Hình trích nguyên từ bài báo [1]: Fig. 2 — Framework of ExploitGen (trang 4).")
fit_image(s, "paper_fig2_framework.png", 0.55, 1.70, 9.3, 4.0)
tx(s, 0.55, 5.78, 9.3, 0.26,
   "Fig. 2 — Framework of ExploitGen. Yang et al., Journal of Systems and Software 197 (2023) 111577.",
   size=9.5, color=MUTED, italic=True)
tx(s, 0.55, 6.20, 11.6, 0.3,
   "Nhóm giữ nguyên kiến trúc khi tái hiện RQ1; chỉ sửa ba chỗ hard-code CUDA để chạy suy luận trên CPU.",
   size=11.5, color=MUTED)
notes_arch = [
    ("a · Tiền xử lý", "Template Parse tách cặp <NL, CODE> thành Temp-Code, Raw-NL và Temp-NL."),
    ("b · Mô hình", "Hai encoder CodeBERT, semantic attention, fusion, residual và decoder sinh Temp-Code."),
    ("c · Ứng dụng", "Beam Search sinh Temp-Code, rồi khôi phục Raw-Code nhờ Slot-map."),
]
for i, (head, body) in enumerate(notes_arch):
    y = 1.78 + i * 1.62
    tx(s, 10.15, y, 2.6, 0.3, head, size=13.5, color=INK, bold=True)
    tx(s, 10.15, y + 0.33, 2.65, 1.1, body, size=11.5, color=MUTED, spacing=1.3)
note(s, "Đây là Fig. 2 trong bài báo gốc, nhóm trích nguyên từ PDF. Hình cho thấy trọn quy trình: "
        "phần a tiền xử lý cặp NL và mã thành Temp-Code, Raw-NL, Temp-NL; phần b là mô hình với hai "
        "encoder CodeBERT, semantic attention, fusion, residual và decoder; phần c là lúc suy luận: "
        "beam search sinh Temp-Code rồi khôi phục Raw-Code nhờ slot map. Nhóm giữ nguyên kiến trúc, "
        "chỉ sửa ba chỗ hard-code CUDA để chạy trên CPU.")

# =========================================================================== 05 kiến trúc chi tiết
s = page("Kiến trúc · chi tiết", "Hai encoder CodeBERT, attention 12 lớp, fusion và residual.", 5,
         "Hình trích nguyên từ bài báo [1]: Fig. 5 — Framework of our proposed approach ExploitGen (trang 5).")
fit_image(s, "paper_fig5_model.png", 0.55, 1.72, 7.5, 4.85)
tx(s, 0.55, 6.64, 7.5, 0.26,
   "Fig. 5 — Framework of our proposed approach ExploitGen (Yang et al., JSS 197, 2023).",
   size=9.5, color=MUTED, italic=True)
notes_model = [
    ("Hai encoder", "Raw Encoder P(X) và Temp Encoder P(X') khởi tạo từ CodeBERT, không chia sẻ trọng số."),
    ("Semantic attention", "Lấy hidden state của cả 12 lớp (C1…C12), gán trọng số αᵢ rồi tổng hợp."),
    ("Fusion", "Kết hợp biểu diễn raw và template theo concat / diff / product (G1, G2, G3)."),
    ("Residual + decoder", "Cộng biểu diễn raw trước decoder; beam search sinh Temp-Code. Residual hiện bị hard-code trong model.py."),
]
for i, (head, body) in enumerate(notes_model):
    y = 1.78 + i * 1.22
    tx(s, 8.65, y, 3.95, 0.3, head, size=13.5, color=INK, bold=True)
    tx(s, 8.65, y + 0.31, 4.0, 0.82, body, size=11.2, color=MUTED, spacing=1.28)
note(s, "Fig. 5 trong bài báo gốc mô tả chi tiết mô hình. Có hai encoder cùng khởi tạo từ CodeBERT nhưng "
        "không chia sẻ trọng số: Raw Encoder mã hóa mô tả gốc, Temp Encoder mã hóa mô tả template. "
        "Semantic attention lấy hidden state của cả 12 lớp, học trọng số cho từng lớp rồi tổng hợp. "
        "Fusion kết hợp hai biểu diễn theo concat/diff/product; residual cộng biểu diễn raw trước decoder. "
        "Decoder sinh Temp-Code bằng beam search. Trong mã nguồn gốc, residual bị hard-code nên không thể "
        "tắt để làm ablation RQ3 — đây là lý do kỹ thuật nhóm đã nêu.")

# =========================================================================== 06 thiết kế
s = page("Thiết kế thực nghiệm", "Ba độ đo, hai ngôn ngữ, một giới hạn 64 token.", 6,
         "Dữ liệu gốc của bài báo; RQ2 + RQ3 ước tính 16–26 giờ GPU.")
stats = [("14.790 / 3.105", "mẫu train · Python / Assembly"),
         ("375 / 305", "mẫu test · Python / Assembly"),
         ("64", "token tối đa cho nguồn và đích"),
         ("3", "độ đo: BLEU-4 · ROUGE-W · EM")]
for i, (big, lab) in enumerate(stats):
    stat(s, M + i * 3.02, 1.72, 2.85, big, lab, big_size=30)
rows = [["RQ1", "So sánh ExploitGen với 7 mô hình trên hai ngôn ngữ",
         "Đã tái hiện"],
        ["RQ2", "Template augmentation và trích slot có thực sự cần thiết?",
         "Chưa — thiếu cờ ablation"],
        ["RQ3", "Attention và residual đóng góp bao nhiêu?",
         "Chưa — residual hard-code"]]
table(s, M, 3.55, 11.83, ["Câu hỏi", "Nội dung", "Trạng thái"], rows,
      [1.0, 7.1, 3.2], font=12.8, header_size=10.5, row_h=0.52)
tx(s, M, 5.95, 11.5, 0.6,
   "Nhóm chọn **tái hiện trọn vẹn RQ1** và ghi rõ RQ2/RQ3 là phần chưa hoàn thành, "
   "thay vì suy diễn từ số liệu có sẵn.",
   size=13, color=MUTED, spacing=1.3)
note(s, "Thiết kế bám đúng bài báo: 14.790 mẫu Python và 3.105 mẫu Assembly để train; test 375 và 305. "
        "Ba độ đo BLEU-4, ROUGE-W, Exact Match; giới hạn 64 token. Nhóm tái hiện RQ1. RQ2 và RQ3 "
        "chưa làm vì script không có cờ ablation, residual bị hard-code, và ngân sách GPU 16–26 giờ.")

# =========================================================================== 06 Assembly
s = page("Kết quả · Assembly", "Đứng nhì về BLEU và ROUGE, nhưng chỉ thứ ba về EM.", 7,
         "7 dòng đầu tính lại từ post_result; BLEU-4 là NLTK nhóm tự tính · dòng cuối là checkpoint nhóm train trên Colab.")
asm_rows = [["Seq2Seq", "33,03", "56,24", "32,13"],
            ["Transformer", "69,74", "59,43", "38,03"],
            ["CodeBERT", "81,70", "67,35", "51,80"],
            ["CodeGPT", "46,64", "66,51", "48,20"],
            ["CodeGPT_Adapted", "22,67", "68,61", "61,31"],
            ["DualSC", "75,70", "64,70", "50,16"],
            ["ExploitGen (tái lập)", "91,65", "74,25", "66,89"],
            ["ExploitGen (nhóm)", "85,96", "70,54", "55,08"]]
table(s, M, 1.72, 7.35, ["Mô hình", "BLEU-4", "ROUGE-W", "EM"], asm_rows,
      [2.55, 1.15, 1.15, 1.0], font=12.2, header_size=10.2, row_h=0.42, highlight=(7,))
highlights = [("#2", "BLEU-4 · 85,96", "sau ExploitGen paper 88,70 (NLTK tái lập 91,65)"),
              ("#2", "ROUGE-W · 70,54", "sau ExploitGen paper 74,25"),
              ("#3", "EM · 55,08", "sau 66,89 và CodeGPT_Adapted 61,31")]
for i, (rank, head, sub) in enumerate(highlights):
    y = 1.72 + i * 1.38
    tx(s, 8.55, y, 0.75, 0.5, rank, size=22, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, 9.25, y + 0.02, 3.5, 0.32, head, size=14.5, color=INK, bold=True)
    tx(s, 9.25, y + 0.38, 3.55, 0.6, sub, size=11.5, color=MUTED, spacing=1.25)
tx(s, 8.55, 5.95, 4.2, 0.8,
   "Vượt 6 baseline còn lại ở BLEU/ROUGE, nhưng **không** vượt CodeGPT_Adapted ở EM.",
   size=12, color=MUTED, spacing=1.3)
note(s, "Trên Assembly, mô hình nhóm đạt 85,96 BLEU-4, 70,54 ROUGE-W và 55,08 EM: nhì ở BLEU/ROUGE "
        "sau ExploitGen paper (BLEU 88,70; NLTK tái lập 91,65) và ROUGE-W 74,25, nhưng EM chỉ thứ ba sau 66,89 và 61,31. Đây là điểm nhóm đã sửa so với kết luận "
        "sơ bộ trước đây — không phải cứ thêm ngữ cảnh là EM tăng.")

# =========================================================================== 07 Python
s = page("Kết quả · Python", "Thứ hai BLEU-4; ROUGE-W và EM xếp thứ tư.", 8,
         "7 dòng đầu tính lại từ post_result; BLEU-4 là NLTK nhóm tự tính · EM pipeline 54,67% vs EM token 55,20% (22/375 TokenizeFail).")
py_rows = [["Seq2Seq", "41,10", "60,13", "37,33"],
           ["Transformer", "57,77", "63,11", "41,07"],
           ["CodeBERT", "73,43", "72,79", "59,47"],
           ["CodeGPT", "53,72", "67,19", "48,80"],
           ["CodeGPT_Adapted", "68,24", "71,52", "62,67"],
           ["DualSC", "63,82", "67,16", "53,87"],
           ["ExploitGen (tái lập)", "78,44", "75,68", "70,93"],
           ["ExploitGen (nhóm)", "73,45", "70,69", "54,67"]]
table(s, M, 1.72, 7.35, ["Mô hình", "BLEU-4", "ROUGE-W", "EM"], py_rows,
      [2.55, 1.15, 1.15, 1.0], font=12.2, header_size=10.2, row_h=0.42, highlight=(7,))
highlights = [("#2", "BLEU-4 · 73,45", "sau ExploitGen tái lập 78,44; hơn CodeBERT 0,02"),
              ("#4", "ROUGE-W · 70,69", "sau ExploitGen, CodeBERT, CodeGPT_Adapted"),
              ("#4", "EM · 54,67", "sau ExploitGen 70,93, CodeGPT_Adapted, CodeBERT")]
for i, (rank, head, sub) in enumerate(highlights):
    y = 1.72 + i * 1.38
    tx(s, 8.55, y, 0.75, 0.5, rank, size=22, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, 9.25, y + 0.02, 3.5, 0.32, head, size=14.5, color=INK, bold=True)
    tx(s, 9.25, y + 0.38, 3.55, 0.6, sub, size=11.5, color=MUTED, spacing=1.25)
tx(s, 8.55, 5.85, 4.2, 1.1,
   "Thấp hơn paper; khác biệt huấn luyện có thể góp phần: `codebert-base` thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage, lr/batch khác.",
   size=11.8, color=MUTED, spacing=1.3)
note(s, "Trên Python, mô hình nhóm đạt 73,45 BLEU-4 (NLTK), 70,69 ROUGE-W và 54,67 EM. Theo BLEU-4 "
        "xếp thứ hai (sau ExploitGen tái lập 78,44, chỉ hơn CodeBERT 0,02); theo ROUGE-W và EM xếp thứ tư, "
        "thấp hơn ExploitGen của bài báo (75,68 / 70,93). Mức thấp hơn có thể liên quan tới khác biệt huấn "
        "luyện: dùng microsoft/codebert-base thay vì FG-CodeBERT, không có DAPT/TAPT/two-stage, "
        "lr 5e-5/batch 16 thay vì 4e-5/batch 32 (chưa ablation riêng từng yếu tố). BLEU-4 là implementation NLTK của nhóm, không so "
        "trực tiếp với BLEU trong paper.")

# =========================================================================== 08 độ tin cậy
s = page("Độ tin cậy", "Số của nhóm thấp hơn paper — và có lý do.", 9,
         "Baseline tính lại từ post_result: ROUGE-W/EM khớp gần Paper Table 4; BLEU-4 là NLTK nhóm tự tính.")
delta = [["Assembly", "−2,74", "−3,71", "−11,81"],
         ["Python", "−17,82", "−4,99", "−16,26"]]
table(s, M, 1.75, 7.1, ["Self − ExploitGen paper", "BLEU-4", "ROUGE-W", "EM"], delta,
      [2.6, 1.1, 1.2, 1.0], font=13.5, header_size=10.0, row_h=0.5)
reasons = [
    ("01", "Khác biệt huấn luyện", "Dùng microsoft/codebert-base thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage; lr 5e-5/batch 16 vs 4e-5/32 (khác biệt, chưa ablation)."),
    ("02", "Train một lần", "Colab T4, early-stop sau 3 lần eval, không có log loss để đối chiếu hội tụ."),
    ("03", "Giới hạn 64 token", "44,6% mẫu Assembly sai, chủ yếu thiếu/thừa lệnh và sai thanh ghi; tokenizer đã pin đúng."),
]
for i, (num, head, body) in enumerate(reasons):
    y = 1.72 + i * 1.55
    tx(s, 8.15, y, 0.45, 0.26, num, size=10.5, color=ACCENT, bold=True)
    tx(s, 8.62, y - 0.02, 3.9, 0.3, head, size=13.5, color=INK, bold=True)
    tx(s, 8.62, y + 0.33, 3.95, 0.95, body, size=11.5, color=MUTED, spacing=1.3)
tx(s, M, 5.55, 7.1, 1.1,
   "Khoảng cách lớn nhất ở EM Python và EM Assembly. Khác biệt cấu hình huấn luyện và giới hạn độ dài "
   "có thể góp phần giải thích; BLEU còn khác implementation nên chỉ so tương đối.",
   size=12.5, color=MUTED, spacing=1.3)
note(s, "Slide này trả lời trước câu hỏi vì sao self thấp hơn paper. ROUGE-W/EM của baseline tính lại "
        "khớp Paper Table 4, nên chênh lệch chủ yếu đến từ checkpoint tự huấn luyện: base model khác, "
        "không có DAPT/TAPT/two-stage, lr/batch khác, train một lần, early-stop, cắt 64 token (đây là "
        "các giả thuyết chưa ablation riêng từng yếu tố). BLEU-4 "
        "dùng NLTK smoothing method4, không so trực tiếp với BLEU của paper.")

# =========================================================================== 09 lỗi
s = page("Phân tích lỗi", "Assembly sai cấu trúc; Python sai literal và định danh.", 10,
         "Một mẫu có thể thuộc nhiều nhóm; EM token 55,41% (ASM) và 55,20% (PY); EM pipeline 55,08% / 54,67%.")
fit_image(s, "fig_error_analysis.png", 0.5, 1.66, 8.05, 4.55)
blocks = [("Assembly · 136/305",
           ["Thiếu token 27,9% · thừa token 22,8%",
            "Sai thanh ghi 19,1% · sai nhãn nhảy 9,6%",
            "Cặp phổ biến: `shellcode → port` (9), `ecx → eax` (5)"]),
          ("Python · 168/375",
           ["Sai literal 46,4% · sai định danh 42,9%",
            "Thiếu token 22,0% · thừa token 12,5%",
            "Cặp phổ biến: `b → bytes` (10), `) → \\x31` (10)"])]
for i, (head, lines) in enumerate(blocks):
    y = 1.72 + i * 2.55
    tx(s, 8.85, y, 3.85, 0.3, head, size=13, color=INK, bold=True)
    tx(s, 8.85, y + 0.4, 3.9, 1.5, lines, size=11.3, color=MUTED, spacing=1.45,
       space_after=4)
note(s, "Lỗi Assembly tập trung ở token cấu trúc: thiếu/thừa lệnh, sai thanh ghi, sai nhãn nhảy — hệ quả "
        "của việc cắt 64 token. Python sai literal và định danh: mô hình sinh đúng khung nhưng chọn sai "
        "chuỗi byte hay tên hàm. Chỉ cần một literal sai là EM bằng 0, nên EM thấp hơn BLEU nhiều. "
        "Python còn 22/375 snippet không parse được bằng tree-sitter (TokenizeFail) nên giữ nguyên chuỗi gốc.")

# =========================================================================== 10 phát hiện
s = page("Tái lập", "Bốn lỗi trong mã nguồn gốc — và cách nhóm xử lý.", 11,
         "Chi tiết ở Bảng 3.8 của báo cáo; các sửa đổi đã commit vào kho mã.")
findings = [
    ("01", "Hard-code CUDA", "Ba chỗ gọi torch.cuda trong model.py khiến máy CPU không chạy được.",
     "Sửa theo device của encoder; beam search và demo chạy CPU."),
    ("02", "Tokenizer lệch phiên bản", "code_tokenize 0.2.1 không tương thích tree_sitter 0.26.0 → fallback âm thầm.",
     "Pin tree-sitter 0.21.3 + grammar v0.21.0; đếm TokenizeFail; self Python 73,45/70,69/54,67."),
    ("03", "Thiếu loader, sai thứ tự metric", "Repo gốc thiếu utils/__init__.py; model.py gọi evaluate_list ngược chiều.",
     "Viết lại loader, train CLI, decanonicalize_batch.py; sửa evaluate_list(hyp, ref)."),
    ("04", "Chặn ablation", "Residual viết cứng; script cố định các cờ kiến trúc.",
     "Ghi nhận giới hạn; đề xuất cờ --no_* cho hướng phát triển."),
]
for i, (num, head, prob, fix) in enumerate(findings):
    x = M + (i % 2) * 5.95
    y = 1.75 + (i // 2) * 2.45
    tx(s, x, y, 0.5, 0.3, num, size=11, color=ACCENT, bold=True)
    tx(s, x + 0.5, y - 0.03, 5.2, 0.3, head, size=14.5, color=INK, bold=True)
    tx(s, x + 0.5, y + 0.36, 5.2, 0.72, prob, size=11.5, color=MUTED, spacing=1.3)
    tx(s, x + 0.5, y + 1.12, 5.2, 0.72, "→ " + fix, size=11.5, color=BODY, spacing=1.3)
note(s, "Bốn phát hiện khi tái lập. Một: model.py hard-code CUDA ba chỗ. Hai: xung đột tokenizer làm "
        "clean_code_python fallback âm thầm, đã pin đúng bộ và đếm TokenizeFail. Ba: thiếu loader, "
        "evaluate_list gọi ngược chiều, chưa có script decanonicalize batch. Bốn: residual hard-code "
        "nên không thể tạo biến thể ablation — lý do kỹ thuật của việc chưa làm RQ2/RQ3.")

# =========================================================================== 11 divider
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = WHITE
tx(s, 0.55, 1.05, 4.0, 3.6, "02", size=190, color=FAINT, font=TITLE_FONT, bold=True, spacing=0.8)
tx(s, 5.35, 2.05, 7.2, 0.3, "PHẦN HAI", size=10, color=ACCENT, bold=True, spc=160)
tx(s, 5.35, 2.45, 7.3, 0.9, "Ba hướng mở rộng ngoài bài báo", size=33, color=INK,
   font=TITLE_FONT, bold=True, spacing=1.05)
tx(s, 5.35, 3.55, 7.0, 1.3,
   "Dữ liệu CVE mới 2024–2026 · baseline LLM zero-shot · validator cú pháp và sandbox",
   size=15.5, color=MUTED, spacing=1.35)
tx(s, 5.35, 5.25, 7.0, 0.3, "Mỗi hướng đều có mã nguồn, dữ liệu và lệnh tái lập.", size=11.5,
   color=MUTED, italic=True)
footer(s, "Tiêu chí 4 — phần mở rộng ngoài phạm vi bài báo gốc.", 12)
note(s, "Phần hai gồm ba hướng mở rộng: bộ dữ liệu CVE 2024–2026 và đánh giá ngoài miền; benchmark "
        "LLM zero-shot; và validator hai lớp. Cả ba đều có trong app demo và có lệnh tái lập.")

# =========================================================================== 12 CVE data
s = page("Hướng A · Dữ liệu", "30 PoC thật, công bố 2024–2026, không mẫu nào quá cũ.", 13,
         "Nguồn: Exploit-DB + CVE Services API; 29/30 mẫu có mô tả CVE.")
stats = [("30", "PoC Python thật"),
         ("25/30", "thuộc năm 2025–2026"),
         ("5.988", "ký tự trung vị"),
         ("0,9776", "roundtrip similarity")]
for i, (big, lab) in enumerate(stats):
    stat(s, M + i * 3.02, 1.7, 2.9, big, lab, big_size=32)
fit_image(s, "fig_cve_stats.png", 0.55, 3.15, 11.9, 3.55)
note(s, "Hướng A thu thập 30 PoC Python thật từ Exploit-DB: 15 mẫu năm 2026, 10 mẫu 2025, 5 mẫu 2024; "
        "ngày công bố PoC từ tháng 4 đến tháng 11 năm 2026. Canonicalize thành công 30/30, roundtrip "
        "trung bình 0,9776. Độ dài mã trung vị gần 6.000 ký tự, lớn hơn hai bậc so với dữ liệu train.")

# =========================================================================== 13 domain shift
s = page("Hướng A · Ngoài miền", "PoC thật dài gấp 45 lần — mô hình không tổng quát hóa.", 14,
         "Beam 2 · CPU · 60,1 giây cho 30 mẫu; tham chiếu raw_code.")
fit_image(s, "fig_domain_shift.png", 0.5, 1.62, 7.7, 3.05)
stats = [("512", "token mã trung vị (test: 11)"),
         ("100%", "mẫu vượt giới hạn 64 token"),
         ("0%", "EM zero-shot trên 30 CVE")]
for i, (big, lab) in enumerate(stats):
    y = 1.66 + i * 1.02
    tx(s, 8.55, y, 1.75, 0.55, big, size=27, color=ACCENT, font=TITLE_FONT, bold=True)
    tx(s, 10.25, y + 0.04, 2.6, 0.7, lab, size=10.5, color=MUTED, spacing=1.2)
code_panel(s, M, 4.85, 11.83, 1.45,
           "CVE-2026-59726  →  return Ruflo.Bridge 'RufRoot' Unauthenticated\n"
           "CVE-2026-87902  →  WordPress.7.0.2(Path, Travesal)",
           size=10.2, label="Ví dụ output decanonicalize")
tx(s, M, 6.45, 11.5, 0.3,
   "Mô hình “nhại” lại tên sản phẩm trong mô tả thay vì sinh thao tác khai thác; syntax-valid chỉ 40%.",
   size=11.5, color=MUTED, italic=True)
note(s, "Đây là phát hiện quan trọng nhất của Hướng A. Mô tả CVE dài tương đương dữ liệu train, nhưng mã "
        "trung vị 512 token, 100% vượt giới hạn 64. Zero-shot cho EM bằng 0, BLEU gần 0, syntax-valid "
        "40%. Ví dụ output cho thấy mô hình nhại tên sản phẩm. Kết luận trung thực: không tổng quát hóa "
        "sang PoC dài; bộ dữ liệu là benchmark ngoài miền cho hướng hybrid.")

# =========================================================================== 14 LLM
s = page("Hướng B1", "Python ngắn: kết quả trộn lẫn; CVE dài: cả hai về 0.", 15,
         "Zero-shot, một lượt, không tool · 50/375 mẫu · LLM có nguy cơ nhiễm dữ liệu công khai.")
llm_rows = [["Python-50 · ExploitGen", "72,87", "66,29", "36,00", "76,0%"],
            ["Python-50 · DeepSeek", "59,23", "70,44", "58,00", "80,0%"],
            ["CVE-30 · ExploitGen", "0,00", "0,11", "0,00", "40,0%"],
            ["CVE-30 · DeepSeek", "1,04", "1,85", "0,00", "100,0%"]]
table(s, M, 1.75, 11.83, ["Tập dữ liệu / mô hình", "BLEU-4", "ROUGE-W", "EM", "Syntax-valid"],
      llm_rows, [4.6, 1.25, 1.35, 1.1, 1.6], font=12.2, header_size=10.2, row_h=0.46,
      highlight=(1,))
tx(s, M, 4.45, 11.5, 1.0,
   "Trên Python snippet ngắn, kết quả trộn lẫn: ExploitGen cao hơn BLEU-4 (72,87 vs 59,23) nhưng thấp "
   "hơn ROUGE-W/EM (66,29/36,00 vs 70,44/58,00) và syntax-valid (76% vs 80%).",
   size=12.5, color=MUTED, spacing=1.35)
tx(s, M, 5.72, 11.5, 0.9,
   "Trên CVE dài, cả hai gần 0 về trùng khớp bề mặt; DeepSeek syntax-valid 100% và sinh script dài "
   "hơn (1.234,8 ký tự) so với ExploitGen 40% (≤64 token). 22/30 ref và 7/30 prediction fallback tokenizer.",
   size=12.0, color=MUTED, spacing=1.35)
note(s, "Hướng B1 dùng DeepSeek V4.1 Flash zero-shot. Trên 50 mẫu Python, kết quả trộn lẫn: ExploitGen "
        "cao hơn BLEU-4 (72,87 vs 59,23) nhưng thấp hơn ROUGE-W (66,29 vs 70,44), EM (36,00 vs 58,00) và "
        "syntax-valid (76% vs 80%). Trên CVE dài, cả hai EM bằng 0; DeepSeek hơn ở syntax-valid (100%) và "
        "độ dài. Nhóm nêu rõ hai hạn chế: cỡ mẫu nhỏ và nguy cơ contamination.")

# =========================================================================== 15 validator
s = page("Hướng B2", "23% mã Python sinh ra không parse được.", 16,
         "Python: ast.parse · Assembly: nasm -f bin (fallback heuristic) · sandbox timeout 5 giây.")
tx(s, M, 1.75, 0.9, 0.3, "Python", size=11, color=MUTED, bold=True, spc=100)
tx(s, M, 2.08, 4.6, 0.9, "76,8%", size=52, color=ACCENT, font=TITLE_FONT, bold=True)
tx(s, M + 2.55, 2.35, 2.4, 0.4, "288 / 375 mẫu", size=13, color=MUTED)
tx(s, M, 3.35, 0.9, 0.3, "Assembly", size=11, color=MUTED, bold=True, spc=100)
tx(s, M, 3.68, 4.6, 0.9, "56,07%", size=52, color=ACCENT, font=TITLE_FONT, bold=True)
tx(s, M + 2.55, 3.95, 2.6, 0.4, "171 / 305 mẫu", size=13, color=MUTED)
layers = [("Lớp 1 · Tĩnh", "ast.parse cho Python; nasm -f bin cho Assembly. Luôn chạy, không cần quyền."),
          ("Lớp 2 · Sandbox", "Subprocess cô lập, timeout 5 giây, TEMP riêng. Docker là tuỳ chọn chưa kiểm chứng.")]
for i, (head, body) in enumerate(layers):
    y = 1.78 + i * 1.55
    tx(s, 6.55, y, 5.9, 0.3, head, size=14, color=INK, bold=True)
    tx(s, 6.55, y + 0.35, 5.95, 0.95, body, size=12, color=MUTED, spacing=1.35)
tx(s, M, 5.55, 11.6, 1.1,
   "Assembly đầu ra là fragment còn `varN` và literal `\\n`, nên tỷ lệ thấp phản ánh cả hạn chế dữ liệu "
   "lẫn mô hình. Validator dùng để lọc và cảnh báo, không phải metric duy nhất.",
   size=12, color=MUTED, spacing=1.35)
note(s, "Validator hai lớp: lớp tĩnh dùng ast.parse hoặc nasm; lớp sandbox chạy subprocess với timeout. "
        "Kết quả: Python 76,8% hợp lệ, Assembly 56,07%. Con số Assembly thấp vì đầu ra là fragment, "
        "không phải chương trình hoàn chỉnh. Docker có code nhưng chưa kiểm chứng runtime.")

# =========================================================================== 16 demo
s = page("Demo", "Sáu tab, chạy trên CPU, không cần GPU.", 17,
         "AppTest: 6 tab · 5 bảng · 0 exception · smoke test khớp ground truth.")
tabs = [("Sinh mã", "Nhập mô tả hoặc chọn mẫu; xem temp_nl, slot map, temp_code và raw_code."),
        ("Slot Map", "Canonicalize thật bằng OurCanonical, không mô phỏng bằng regex."),
        ("RQ1 & lỗi", "Bảng 8 mô hình, nhóm lỗi và ví dụ đúng/sai trên hai ngôn ngữ."),
        ("Validator", "Dán mã, chạy ast.parse hoặc nasm, tuỳ chọn sandbox."),
        ("CVE mới", "Domain shift, chọn CVE, xem PoC gốc và sinh zero-shot."),
        ("LLM Benchmark", "Bảng so sánh DeepSeek và ExploitGen trên CVE và Python-50.")]
for i, (head, body) in enumerate(tabs):
    x = M + (i % 3) * 4.0
    y = 1.75 + (i // 3) * 2.15
    tx(s, x, y, 0.4, 0.26, f"0{i + 1}", size=9.5, color=ACCENT, bold=True)
    tx(s, x + 0.42, y - 0.04, 3.3, 0.3, head, size=14, color=INK, bold=True)
    tx(s, x + 0.42, y + 0.34, 3.35, 1.0, body, size=11.5, color=MUTED, spacing=1.3)
tx(s, M, 6.05, 11.6, 0.6,
   "Smoke test: Assembly mẫu 0 → `_start :` · Python mẫu 0 → `bad_chars = '\\x0a\\x00\\x0d'`.",
   size=12, color=MUTED)
note(s, "Demo gồm sáu tab, chạy cục bộ trên CPU nhờ patch CUDA. Tab sinh mã gọi model thật; tab slot map "
        "gọi OurCanonical thật; tab RQ1 đọc kết quả trong result; tab validator gọi validator.py; tab CVE "
        "và tab LLM đọc dữ liệu đã sinh. AppTest 0 exception, smoke test khớp ground truth.")

# =========================================================================== 17 hạn chế
s = page("Giới hạn", "Những gì đồ án chưa làm được.", 18,
         "Các hạn chế này được nêu ở Chương 6 của báo cáo, không chỉ nói khi bảo vệ.")
limits = [
    ("01", "RQ2 và RQ3", "Thiếu cờ ablation, residual hard-code, ngân sách 16–26 giờ GPU."),
    ("02", "Baseline", "7 dòng lấy từ post_result của tác giả, chưa huấn luyện lại."),
    ("03", "Huấn luyện", "Không log loss/ppl; dùng codebert-base thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage, lr/batch khác paper (khác biệt, chưa ablation)."),
    ("04", "Đánh giá", "BLEU/ROUGE/EM không đo thực thi; BLEU là NLTK nhóm tự tính; chưa có human evaluation."),
    ("05", "Mở rộng", "30 CVE, một LLM, 80 mẫu; validator mới dừng ở cú pháp."),
]
for i, (num, head, body) in enumerate(limits):
    x = M + (i % 2) * 5.95
    y = 1.78 + (i // 2) * 1.52
    tx(s, x, y, 0.45, 0.26, num, size=10, color=ACCENT, bold=True)
    tx(s, x + 0.45, y - 0.03, 5.2, 0.3, head, size=13.5, color=INK, bold=True)
    tx(s, x + 0.45, y + 0.32, 5.25, 0.8, body, size=11.5, color=MUTED, spacing=1.3)
note(s, "Nhóm nêu năm hạn chế: RQ2/RQ3 chưa làm; baseline không huấn luyện lại; không có log huấn luyện; "
        "metric không đo thực thi và chưa có human evaluation; dữ liệu mở rộng còn nhỏ. Những điều này "
        "đã ghi trong báo cáo, không phải chỉ nói khi bị hỏi. Về phương pháp ExploitGen: ưu điểm là "
        "canonicalization + slot map thu hẹp không gian sinh mã, hai encoder + semantic attention + "
        "residual khai thác cả raw_nl và template; nhược điểm là phụ thuộc slot map, giới hạn 64 token, "
        "nặng khi huấn luyện/khó ablation và metric bề mặt không đo thực thi (Mục 2.6).")

# =========================================================================== 18 kết luận
s = page("Kết luận", "Ba điều nhóm mang về.", 19,
         "github.com/HLong145/NT521_project · Nhóm 04 · NT521")
msgs = [("01", "RQ1 tái hiện có kiểm chứng",
         "Assembly #2 BLEU/ROUGE nhưng #3 EM; Python #2 BLEU-4 nhưng #4 ROUGE-W/EM, thấp hơn paper; khác biệt huấn luyện (FG-CodeBERT/DAPT/TAPT/two-stage) có thể góp phần."),
        ("02", "Giới hạn nằm ở dữ liệu",
         "PoC CVE dài gấp 45 lần, vượt 64 token; zero-shot EM = 0."),
        ("03", "Giá trị nằm ở hệ sinh thái",
         "Bộ CVE 2024–2026, validator hai lớp, benchmark LLM, demo 6 tab.")]
for i, (num, head, body) in enumerate(msgs):
    y = 1.78 + i * 1.35
    tx(s, M, y, 0.55, 0.3, num, size=12, color=ACCENT, bold=True)
    tx(s, M + 0.55, y - 0.05, 6.2, 0.32, head, size=16, color=INK, bold=True)
    tx(s, M + 0.55, y + 0.33, 7.0, 0.55, body, size=12.5, color=MUTED, spacing=1.3)
tx(s, M, 5.95, 8.5, 0.35, "Cảm ơn thầy và các bạn đã lắng nghe.", size=16, color=INK, bold=True)
tx(s, M, 6.38, 8.5, 0.3, "Q&A — nhóm sẵn sàng nhận câu hỏi và phản biện.", size=11.5, color=MUTED)
note(s, "Ba thông điệp: một, RQ1 tái hiện có kiểm chứng; hai, giới hạn nằm ở độ dài dữ liệu và ngữ cảnh; "
        "ba, giá trị nằm ở hệ sinh thái đi kèm. Nhóm xin cảm ơn và sẵn sàng trả lời câu hỏi — đặc biệt "
        "về RQ2/RQ3, nguồn số liệu và contamination của LLM.")

prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides))
