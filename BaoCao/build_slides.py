# -*- coding: utf-8 -*-
"""Sinh bộ slide bảo vệ đồ án NT521 – nhóm 04 (PPTX 16:9) bằng python-pptx."""
import os
import re
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

BASE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(BASE, "figures")
OUT = os.path.join(BASE, "NT521_Nhom04_Slide.pptx")

NAVY = RGBColor(0x0B, 0x25, 0x45)
BLUE = RGBColor(0x1D, 0x4E, 0x89)
TEAL = RGBColor(0x0E, 0x74, 0x90)
ORANGE = RGBColor(0xF5, 0x9E, 0x0B)
ORANGE_D = RGBColor(0xB4, 0x53, 0x09)
GREEN = RGBColor(0x16, 0xA3, 0x4A)
RED = RGBColor(0xDC, 0x26, 0x26)
INK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0x64, 0x74, 0x8B)
LIGHT = RGBColor(0xF1, 0xF5, 0xF9)
PALE_BLUE = RGBColor(0xEA, 0xF2, 0xFB)
PALE_ORANGE = RGBColor(0xFF, 0xF7, 0xED)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Segoe UI"
CODE = "Consolas"
SW, SH = 13.333, 7.5

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]

_TOK = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def _rgb_alpha(shape, trans=0):
    pass


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try:
            s.adjustments[0] = radius
        except Exception:
            pass
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def rich(p, text, size=14, color=INK, bold=False, italic=False):
    for part in _TOK.split(text):
        if not part:
            continue
        r = p.add_run()
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            r.text = part[2:-2]; r.font.bold = True; r.font.name = FONT; r.font.size = Pt(size); r.font.color.rgb = color
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            r.text = part[1:-1]; r.font.name = CODE; r.font.size = Pt(size - 1.2); r.font.bold = bold
            r.font.color.rgb = ORANGE_D
        else:
            r.text = part; r.font.bold = bold; r.font.italic = italic; r.font.name = FONT
            r.font.size = Pt(size); r.font.color.rgb = color


def textbox(slide, x, y, w, h, text="", size=14, color=INK, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, italic=False, spacing=1.08, margin=0.04):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = anchor
    lines = text.split("\n") if isinstance(text, str) else text
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing; p.space_after = Pt(0)
        rich(p, line, size=size, color=color, bold=bold, italic=italic)
    return tb


def bullets(slide, x, y, w, h, items, size=14.5, color=INK, gap=5, bullet="•", spacing=1.08):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.03); tf.margin_top = tf.margin_bottom = Inches(0.02)
    for i, it in enumerate(items):
        if isinstance(it, tuple):
            lvl, text = it
        else:
            lvl, text = 0, it
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spacing; p.space_after = Pt(gap if lvl == 0 else 2)
        prefix = (bullet + "  ") if lvl == 0 else ("   –  ")
        r0 = p.add_run(); r0.text = prefix
        r0.font.name = FONT; r0.font.size = Pt(size if lvl == 0 else size - 1.5)
        r0.font.color.rgb = BLUE if lvl == 0 else GREY; r0.font.bold = (lvl == 0)
        rich(p, text, size=size if lvl == 0 else size - 1.5, color=color if lvl == 0 else GREY)
    return tb


def base_slide(tag, title, page, title_size=24):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid(); slide.background.fill.fore_color.rgb = WHITE
    # thanh trên
    rect(slide, 0, 0, SW, 1.12, fill=NAVY, shape=MSO_SHAPE.RECTANGLE)
    rect(slide, 0, 1.12, SW, 0.055, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.52, 0.12, 10.0, 0.3, tag.upper(), size=10.5, color=ORANGE, bold=True)
    textbox(slide, 0.52, 0.40, 11.6, 0.66, title, size=title_size, color=WHITE, bold=True)
    # footer
    rect(slide, 0.5, 7.10, SW - 1.0, 0.012, fill=BORDER, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, 0.52, 7.15, 8.0, 0.25, "NT521 – Lập trình an toàn  ·  Nhóm 04  ·  Tái hiện & mở rộng ExploitGen",
            size=9, color=GREY)
    textbox(slide, 11.4, 7.15, 1.4, 0.25, f"{page:02d} / 17", size=9, color=GREY, align=PP_ALIGN.RIGHT)
    return slide


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def card(slide, x, y, w, h, title, body, accent=TEAL, fill=LIGHT, title_size=14, body_size=11.5,
         bullet=True, title_color=None):
    rect(slide, x, y, w, h, fill=fill, line=BORDER, lw=0.75)
    rect(slide, x, y, 0.09, h, fill=accent, shape=MSO_SHAPE.RECTANGLE)
    textbox(slide, x + 0.22, y + 0.13, w - 0.32, 0.4, title, size=title_size, bold=True,
            color=title_color or NAVY)
    if isinstance(body, str):
        body = [body]
    if bullet:
        bullets(slide, x + 0.22, y + 0.56, w - 0.32, h - 0.62, body, size=body_size, gap=2)
    else:
        textbox(slide, x + 0.22, y + 0.56, w - 0.32, h - 0.62, body, size=body_size, spacing=1.05)


def code_box(slide, x, y, w, h, text, size=11.5, title=None):
    rect(slide, x, y, w, h, fill=RGBColor(0x0F, 0x17, 0x2A), line=None, radius=0.04)
    rect(slide, x, y, 0.07, h, fill=TEAL, shape=MSO_SHAPE.RECTANGLE)
    ty = y + 0.12
    if title:
        textbox(slide, x + 0.22, y + 0.10, w - 0.3, 0.26, title, size=9.5, color=RGBColor(0x94, 0xA3, 0xB8), bold=True)
        ty = y + 0.36
    tb = slide.shapes.add_textbox(Inches(x + 0.2), Inches(ty), Inches(w - 0.32), Inches(h - (ty - y) - 0.08))
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = 1.0; p.space_after = Pt(0)
        r = p.add_run(); r.text = line; r.font.name = CODE; r.font.size = Pt(size)
        r.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)


def add_table(slide, x, y, w, headers, rows, col_widths, row_h=0.36, font_size=11.5, header_size=11,
              highlight_rows=(), align_center_from=1):
    nr, nc = len(rows) + 1, len(headers)
    hdr_h = 0.40
    total_h = hdr_h + row_h * len(rows)
    gf = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(total_h))
    tbl = gf.table
    # tắt banding mặc định để tự tô màu
    tblPr = tbl._tbl.tblPr
    tblPr.set("bandRow", "0"); tblPr.set("firstRow", "1")
    tot = sum(col_widths)
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = Inches(w * cw / tot)
    tbl.rows[0].height = Inches(hdr_h)
    for ri in range(1, nr):
        tbl.rows[ri].height = Inches(row_h)
    for ci, h in enumerate(headers):
        c = tbl.cell(0, ci)
        c.fill.solid(); c.fill.fore_color.rgb = NAVY
        c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.02)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = c.text_frame; tf.word_wrap = True
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if ci >= align_center_from else PP_ALIGN.LEFT
        r = p.add_run(); r.text = h; r.font.name = FONT; r.font.size = Pt(header_size); r.font.bold = True
        r.font.color.rgb = WHITE
    for ri, row in enumerate(rows, 1):
        hl = (ri - 1) in highlight_rows
        for ci, val in enumerate(row):
            c = tbl.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(0xFE, 0xF3, 0xC7) if hl else (LIGHT if ri % 2 == 0 else WHITE)
            c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.015)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]; p.line_spacing = 1.0
            p.alignment = PP_ALIGN.CENTER if ci >= align_center_from else PP_ALIGN.LEFT
            rich(p, str(val), size=font_size, color=INK, bold=hl)
    return tbl


def image_fit(slide, filename, x, y, max_w, max_h, border=True):
    from PIL import Image
    path = os.path.join(FIG, filename)
    iw, ih = Image.open(path).size
    ar = iw / ih
    w = max_w; h = w / ar
    if h > max_h:
        h = max_h; w = h * ar
    left = x + (max_w - w) / 2; top = y + (max_h - h) / 2
    if border:
        rect(slide, left - 0.03, top - 0.03, w + 0.06, h + 0.06, fill=WHITE, line=BORDER, lw=0.75, radius=0.02)
    slide.shapes.add_picture(path, Inches(left), Inches(top), Inches(w), Inches(h))
    return left, top, w, h


def banner(slide, x, y, w, h, text, fill=PALE_ORANGE, bar=ORANGE, color=INK, size=13.5, bold_prefix=None):
    rect(slide, x, y, w, h, fill=fill, line=BORDER, lw=0.75)
    rect(slide, x, y, 0.08, h, fill=bar, shape=MSO_SHAPE.RECTANGLE)
    if bold_prefix:
        tb = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.06), Inches(w - 0.3), Inches(h - 0.1))
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.line_spacing = 1.05
        r = p.add_run(); r.text = bold_prefix + " "; r.font.name = FONT; r.font.size = Pt(size); r.font.bold = True
        r.font.color.rgb = NAVY
        rich(p, text, size=size, color=color)
    else:
        tb = slide.shapes.add_textbox(Inches(x + 0.2), Inches(y + 0.06), Inches(w - 0.3), Inches(h - 0.1))
        tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]; p.line_spacing = 1.05
        rich(p, text, size=size, color=color)


# ============================================================================ 01 COVER
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
rect(s, 0, 0, 0.18, SH, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE)
rect(s, 9.8, 0, 3.55, 0.16, fill=TEAL, shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.85, 0.55, 11.5, 0.35, "ĐẠI HỌC QUỐC GIA TP. HỒ CHÍ MINH  ·  TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN",
        size=12.5, color=RGBColor(0xCB, 0xD5, 0xE1), bold=True)
rect(s, 0.85, 1.06, 3.4, 0.05, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.85, 1.16, 11.6, 0.35, "BÁO CÁO ĐỒ ÁN CUỐI KỲ  ·  MÔN NT521 – LẬP TRÌNH AN TOÀN",
        size=14, color=ORANGE, bold=True)
textbox(s, 0.85, 1.62, 11.7, 1.85,
        "TÁI HIỆN VÀ MỞ RỘNG PHƯƠNG PHÁP\nEXPLOITGEN: SINH MÃ KHAI THÁC\nDỰA TRÊN CODEBERT VỚI TEMPLATE AUGMENTATION",
        size=31, color=WHITE, bold=True, spacing=1.02)
textbox(s, 0.85, 3.92, 11.3, 0.62,
        "Đối tượng tái hiện: “ExploitGen: Template-augmented exploit code generation based on CodeBERT”\n"
        "G. Yang và cộng sự — Journal of Systems and Software, vol. 197 (2023), 111577",
        size=11.5, color=RGBColor(0xCB, 0xD5, 0xE1), italic=True, spacing=1.15)
# card thông tin
rect(s, 0.85, 5.05, 5.45, 1.55, fill=RGBColor(0x13, 0x33, 0x5C), line=RGBColor(0x2D, 0x4E, 0x78), lw=1)
textbox(s, 1.05, 5.18, 5.0, 0.3, "GIẢNG VIÊN HƯỚNG DẪN", size=9.5, color=ORANGE, bold=True)
textbox(s, 1.05, 5.46, 5.0, 0.4, "TS. Phan Thế Duy", size=19, color=WHITE, bold=True)
textbox(s, 1.05, 5.95, 5.0, 0.4, "Nhóm thực hiện: Nhóm 04", size=14, color=RGBColor(0xCB, 0xD5, 0xE1), bold=True)
rect(s, 6.55, 5.05, 5.9, 1.55, fill=RGBColor(0x13, 0x33, 0x5C), line=RGBColor(0x2D, 0x4E, 0x78), lw=1)
members = [("Nguyễn Hoàng Long", "24521005"), ("Lâm Tú Lan", "24520943"),
           ("Nguyễn Lê Thành Nam", "24521113"), ("Dương Phạm Trần Nguyên", "24521175")]
for i, (nm, ms) in enumerate(members):
    col = i % 2; row = i // 2
    textbox(s, 6.72 + col * 2.9, 5.16 + row * 0.66, 2.85, 0.28, nm, size=11.5, color=WHITE, bold=True)
    textbox(s, 6.72 + col * 2.9, 5.41 + row * 0.66, 2.85, 0.24, ms, size=10.5, color=ORANGE)
textbox(s, 0.85, 6.92, 6.0, 0.3, "TP. Hồ Chí Minh, tháng 12 năm 2026", size=10.5, color=RGBColor(0x94, 0xA3, 0xB8))
notes(s, "Kính chào thầy và các bạn. Nhóm 04 xin trình bày đồ án tái hiện và mở rộng phương pháp ExploitGen "
         "– sinh mã khai thác dựa trên CodeBERT với template augmentation. Bài trình bày gồm: đặt vấn đề, "
         "phương pháp, kết quả tái hiện RQ1, phân tích lỗi, ba hướng mở rộng Tiêu chí 4, demo Streamlit và kết luận. "
         "Thời lượng khoảng 10–12 phút, sau đó nhóm sẵn sàng trả lời câu hỏi.")

# ============================================================================ 02 Đặt vấn đề
s = base_slide("Đặt vấn đề", "Tại sao sinh mã khai thác từ mô tả tự nhiên lại khó?", 2)
card(s, 0.55, 1.50, 3.95, 2.15, "Khoảng cách ngữ nghĩa", [
    "Mô tả NL chứa tên hàm, chuỗi, hằng số cụ thể",
    "Mã cần cú pháp chặt (Assembly/Python)",
    "Cùng hành vi nhưng nhiều cách viết định danh"], accent=TEAL)
card(s, 4.69, 1.50, 3.95, 2.15, "Ràng buộc dữ liệu thực tế", [
    "Cặp (mô tả, PoC) thu thập từ Exploit-DB",
    "Mẫu ngắn – dài không đều, nhiều ngôn ngữ",
    "Đánh giá cần cả metric và kiểm tra cú pháp/thực thi"], accent=BLUE)
card(s, 8.83, 1.50, 3.95, 2.15, "Bài toán của đồ án", [
    "Tái hiện ExploitGen (JSS 2023) trên Assembly & Python",
    "Kiểm chứng số liệu RQ1, phân tích lỗi",
    "Mở rộng: CVE mới, LLM baseline, validator, demo"], accent=ORANGE)
rect(s, 0.55, 3.95, 12.23, 1.55, fill=PALE_BLUE, line=BORDER, lw=0.75)
textbox(s, 0.78, 4.08, 5.9, 0.35, "Ý TƯỞNG CỐT LÕI CỦA EXPLOITGEN", size=11, color=BLUE, bold=True)
bullets(s, 0.78, 4.42, 5.9, 1.0, [
    "**Template-based canonicalization:** chuẩn hóa NL + mã, thay định danh bằng `varN`",
    "**Mô hình CodeBERT hai nhánh + semantic attention 12 lớp + fusion + residual**",
    "**Decanonicalization:** khôi phục định danh từ `slot_map`"], size=12.2, gap=2)
code_box(s, 6.85, 4.08, 5.75, 1.30,
         "raw_nl  : initialize bad_chars to the string '\\x0a\\x00\\x0d'\n"
         "temp_nl : initialize var0 to string var2\n"
         "raw_code : bad_chars = '\\x0a\\x00\\x0d'\n"
         "temp_code: var0 = '\\x0a\\x00\\x0d'", size=10.5)
banner(s, 0.55, 5.78, 12.23, 0.85,
       "Bài báo đặt sáu câu hỏi RQ1–RQ6; nhóm tái hiện đầy đủ RQ1, phản ánh một phần RQ2 qua validator cú pháp, còn RQ2–RQ6 được ghi rõ là chưa trọn vẹn.",
       fill=PALE_ORANGE, bar=ORANGE, size=13.5, bold_prefix="Sáu câu hỏi nghiên cứu:")
notes(s, "Exploit code generation khó vì mô tả tự nhiên chứa định danh cụ thể còn mã phải đúng cú pháp. "
         "ExploitGen giải quyết bằng cách canonicalize mô tả và mã thành template có placeholder varN kèm slot map, "
         "dùng CodeBERT hai nhánh với semantic attention 12 lớp, fusion và residual để dự đoán mã canonical rồi khôi phục định danh. "
         "Ví dụ ngay trên slide: raw_nl và raw_code đều được chuẩn hóa thành var0/var2. Bài báo đặt sáu câu hỏi RQ1–RQ6; nhóm tái hiện RQ1 và ghi rõ RQ2–RQ6 chưa trọn vẹn.")

# ============================================================================ 03 Phương pháp
s = base_slide("Phương pháp", "Template-based canonicalization & slot map (OurCanonical)", 3)
code_box(s, 0.55, 1.50, 6.15, 2.0,
         "raw_nl  : remove '\\\\x' from the second argument, decode\n          it in hexadecimal, and save in bad_chars\n"
         "temp_nl : remove var0 from second argument, decode it in\n          hexadecimal, and save in var1\n\n"
         "raw_code : bad_chars = sys.argv[2].replace('\\\\x','').decode('hex')\n"
         "temp_code: var1 = sys.argv[2].replace('\\\\x','').decode('hex')",
         title="VÍ DỤ TỪ data/python/test.csv (mẫu 1)", size=10.2)
card(s, 6.95, 1.50, 5.83, 2.0, "Slot map giữ vai trò gì?", [
    "`var0` ← `'\\\\x'`; `var1` ← `bad_chars`; `var2` ← `2`",
    "Mô hình học **cấu trúc hành vi** trên chuỗi template",
    "Decanonicalize thay placeholder → định danh gốc theo slot map",
    "Python: `code_tokenize`/tree-sitter; Assembly: luật thay chuỗi"], accent=TEAL, body_size=11.5)
card(s, 0.55, 3.72, 3.95, 1.95, "Điểm mạnh", [
    "Thu hẹp không gian đầu ra: không đoán tên biến tự do",
    "Chia sẻ tri thức giữa các cặp NL–mã cùng cấu trúc",
    "Tiền xử lý nhẹ, không cần thêm tham số mô hình"], accent=GREEN, body_size=11.8)
card(s, 4.69, 3.72, 3.95, 1.95, "Giới hạn cốt lõi", [
    "Phụ thuộc chất lượng `slot_map` & parser",
    "Mẫu dài / roundtrip kém → sót placeholder `varN`",
    "Residual bị hard-code → khó tắt khi ablation"], accent=RED, body_size=11.8)
card(s, 8.83, 3.72, 3.95, 1.95, "Số liệu kiểm chứng", [
    "Python: 375 mẫu test canonicalize OK",
    "Bộ CVE mới: 30/30 canonicalize OK",
    "Roundtrip similarity trung bình **0,9776** (min 0,831)"], accent=ORANGE, body_size=11.8)
banner(s, 0.55, 5.86, 12.23, 0.80,
       "Ở dạng canonical, mô hình chỉ cần sinh đúng “khung” mã; tên biến, literal và hằng số được khôi phục ở bước hậu xử lý.",
       fill=LIGHT, bar=TEAL, size=12.5, bold_prefix="Cốt lõi:")
notes(s, "Đây là ví dụ thật trong tập test Python: mô tả và mã gốc được canonicalize thành temp_nl/temp_code với var0, var1. "
         "Slot map lưu lại ánh xạ để decanonicalize sau khi mô hình sinh mã. "
         "Điểm mạnh là thu hẹp không gian đầu ra và chia sẻ tri thức cấu trúc; giới hạn là phụ thuộc parser/slot map, "
         "và trong mã nguồn gốc residual bị hard-code nên không thể tắt để mở rộng ablation RQ5. Bộ CVE mới canonicalize 30/30, roundtrip trung bình 0,9776.")

# ============================================================================ 04 Kiến trúc
s = base_slide("Kiến trúc mô hình", "Kiến trúc ExploitGen: 2 encoder CodeBERT · attention 12 lớp · fusion", 4)
image_fit(s, "fig_architecture.png", 0.45, 1.32, 12.45, 5.35)
banner(s, 0.55, 6.72, 12.23, 0.36,
       "Nguồn: mô tả kiến trúc trong bài báo ExploitGen [JSS 2023] và mã nguồn NTDXYG/ExploitGen (đã sửa lỗi CUDA cho CPU).",
       fill=WHITE, bar=GREY, size=9.5)
notes(s, "Sơ đồ này nhóm vẽ lại theo mô tả bài báo. Đầu vào là mô tả tự nhiên; một nhánh mã hóa raw_nl, nhánh kia nhận cặp temp_nl và temp_code. "
         "Đặc trưng chính là semantic attention: trích hidden_states từ 12 lớp của bộ mã hóa canonical thay vì chỉ lớp cuối; "
         "sau đó fusion (concat/diff/product) và residual connection cộng biểu diễn raw trước khi đưa sang decoder sinh temp_code. "
         "Khi suy luận, decoder dùng beam search; trong đồ án nhóm chạy beam 2–3 trên CPU sau khi patch torch.cuda.")

# ============================================================================ 05 Thiết kế thực nghiệm
s = base_slide("Thiết kế thực nghiệm", "Dữ liệu, độ đo, phạm vi tái hiện", 5)
# 4 stat cards
stats = [("14.790 / 3.105", "Python / Assembly — train"), ("375 / 305", "Python / Assembly — test"),
         ("BLEU-4 · ROUGE-W · EM", "3 độ đo chính (in-domain)"), ("64 token", "Giới hạn nguồn & đích của mô hình")]
for i, (big, small) in enumerate(stats):
    x = 0.55 + i * 3.095
    rect(s, x, 1.45, 2.95, 1.15, fill=LIGHT, line=BORDER, lw=0.75)
    textbox(s, x + 0.15, 1.56, 2.65, 0.45, big, size=17.5 if len(big) < 18 else 13.5, bold=True, color=NAVY)
    textbox(s, x + 0.15, 2.05, 2.65, 0.35, small, size=10, color=GREY)
# table RQ
rows = [["RQ1", "So sánh ExploitGen với 6 baseline (BLEU-4, ROUGE-W, EM)", "✅ Đã tái hiện (Ch. 3)"],
        ["RQ2–RQ3", "Cú pháp/ngữ nghĩa (human eval); ảnh hưởng độ dài NL/mã", "⚠ Một phần / ⛔ Chưa"],
        ["RQ4–RQ6", "Ablation input format, attention/fusion; APT/TST", "⛔ Chưa thực hiện — nêu rõ lý do"]]
add_table(s, 0.55, 2.95, 7.55, ["Câu hỏi", "Nội dung", "Trạng thái"], rows, [1.0, 4.1, 2.6],
          row_h=0.62, font_size=11.0, header_size=10.5)
card(s, 8.35, 2.95, 4.43, 2.35, "Quy trình đánh giá", [
    "7 dòng baseline: tính lại từ `post_result` với ref `test.csv` `raw_code`",
    "Dòng self: suy luận từ checkpoint tự huấn luyện trên Colab",
    "ROUGE-W/EM khớp gần Paper Table 4; BLEU-4 là NLTK nhóm tự tính",
    "`metrics_rq1.py` tái lập đúng tệp kết quả đã lưu"], accent=TEAL, body_size=10.6)
banner(s, 0.55, 5.55, 12.23, 0.95,
       "Nhóm tập trung RQ1 + 4 hướng mở rộng TC4; RQ2–RQ6 được ghi nhận chưa trọn vẹn (thiếu cờ ablation + ngân sách GPU ≥16–26h).",
       fill=PALE_ORANGE, bar=ORANGE, size=13, bold_prefix="Phạm vi trung thực:")
notes(s, "Dữ liệu gồm 14.790 mẫu Python và 3.105 mẫu Assembly cho train; test 375 và 305 mẫu. Độ đo: BLEU-4, ROUGE-W, Exact Match. "
         "Nhóm tái hiện đầy đủ RQ1: 6 baseline lấy từ post_result của tác giả, cộng ExploitGen tính lại và một dòng do nhóm tự huấn luyện trên Colab. "
         "Bài báo có sáu câu hỏi RQ1–RQ6; RQ2–RQ6 chưa trọn vẹn vì thiếu cờ ablation, residual hard-code và ngân sách GPU; "
         "nhóm ghi rõ đây là phạm vi chưa hoàn thành chứ không che giấu.")

# ============================================================================ 06 RQ1 Assembly
s = base_slide("Kết quả RQ1", "Assembly (N = 305): đứng thứ 2 ở BLEU-4/ROUGE-W, thứ 3 ở EM", 6)
rows = [["Seq2Seq", "33,03", "56,24", "32,13"], ["Transformer", "69,74", "59,43", "38,03"],
        ["CodeBERT", "81,70", "67,35", "51,80"], ["CodeGPT", "46,64", "66,51", "48,20"],
        ["CodeGPT_Adapted", "22,67", "68,61", "61,31"], ["DualSC", "75,70", "64,70", "50,16"],
        ["ExploitGen (bài báo)", "91,65", "74,25", "66,89"],
        ["ExploitGen (self — nhóm)", "85,96", "70,54", "55,08"]]
add_table(s, 0.55, 1.42, 7.35, ["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], rows,
          [2.45, 1.25, 1.3, 1.0], row_h=0.365, font_size=11.2, header_size=10.5, highlight_rows=(7,))
card(s, 8.15, 1.42, 4.63, 2.15, "Đọc kết quả", [
    "BLEU-4 85,96 & ROUGE-W 70,54: **#2**, chỉ sau ExploitGen gốc",
    "Vượt 6 baseline ở BLEU-4/ROUGE-W",
    "EM 55,08: **#3**, sau CodeGPT_Adapted (61,31)"], accent=ORANGE, body_size=11.4)
card(s, 8.15, 3.72, 4.63, 2.0, "Ghi chú phương pháp", [
    "Bài báo không báo cáo BLEU-4 chính thức cho ExploitGen",
    "7 dòng trên tái tạo từ `post_result`",
    "Checkpoint nhóm: 1,17 GiB, Colab T4"], accent=GREY, body_size=11.4)
banner(s, 0.55, 5.95, 12.23, 0.72,
       "Sửa lại kết luận sơ bộ: mô hình nhóm KHÔNG vượt CodeGPT_Adapted về EM trên Assembly (55,08% < 61,31%).",
       fill=RGBColor(0xFE, 0xF2, 0xF2), bar=RED, size=12.3, bold_prefix="⚠")
notes(s, "Trên Assembly, mô hình nhóm đạt 85,96 BLEU-4, 70,54 ROUGE-W và 55,08 EM. Như vậy xếp thứ hai ở BLEU-4 và ROUGE-W sau ExploitGen gốc, "
         "nhưng EM chỉ xếp thứ ba sau ExploitGen gốc 66,89 và CodeGPT_Adapted 61,31. Đây là điểm nhóm đã sửa lại so với nhận xét sơ bộ trước đây, "
         "nhấn mạnh trung thực: không phải cứ có ngữ cảnh encoding tốt hơn là EM tăng. 7 dòng baseline được tính lại từ post_result; "
         "ROUGE-W/EM khớp gần Paper Table 4, còn BLEU-4 là NLTK nhóm tự tính.")

# ============================================================================ 07 RQ1 Python
s = base_slide("Kết quả RQ1", "Python (N = 375): thứ hai BLEU-4, thứ tư ROUGE-W và EM", 7)
rows = [["Seq2Seq", "41,10", "60,13", "37,33"], ["Transformer", "57,77", "63,11", "41,07"],
        ["CodeBERT", "73,43", "72,79", "59,47"], ["CodeGPT", "53,72", "67,19", "48,80"],
        ["CodeGPT_Adapted", "68,24", "71,52", "62,67"], ["DualSC", "63,82", "67,16", "53,87"],
        ["ExploitGen (bài báo)", "78,44", "75,68", "70,93"],
        ["ExploitGen (self — nhóm)", "73,45", "70,69", "54,67"]]
add_table(s, 0.55, 1.42, 7.35, ["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], rows,
          [2.45, 1.25, 1.3, 1.0], row_h=0.365, font_size=11.2, header_size=10.5, highlight_rows=(7,))
card(s, 8.15, 1.42, 4.63, 2.15, "Đọc kết quả", [
    "BLEU-4 73,45 (NLTK): **#2**, sau ExploitGen 78,44; hơn CodeBERT 0,02",
    "ROUGE-W 70,69: **#4**, sau ExploitGen/CodeBERT/CodeGPT_Adapted",
    "EM 54,67: **#4**, thấp hơn ExploitGen 70,93"], accent=ORANGE, body_size=11.2)
card(s, 8.15, 3.72, 4.63, 2.0, "Vì sao thấp hơn paper?", [
    "Dùng microsoft/codebert-base thay vì FG-CodeBERT",
    "Không có DAPT/TAPT, không two-stage training",
    "lr 5e-5/batch 16 vs paper 4e-5/batch 32"], accent=GREY, body_size=10.8)
banner(s, 0.55, 5.95, 12.23, 0.72,
       "Baseline tính lại từ post_result: ROUGE-W/EM khớp gần Paper Table 4; BLEU-4 là NLTK nhóm tự tính (không so trực tiếp BLEU paper).",
       fill=LIGHT, bar=BLUE, size=11.6, bold_prefix="Lưu ý:")
notes(s, "Trên Python, mô hình nhóm đạt 73,45 BLEU-4 (NLTK), 70,69 ROUGE-W, 54,67 EM — xếp thứ hai BLEU-4 (sau ExploitGen 78,44, chỉ hơn CodeBERT 0,02) "
         "nhưng thứ tư ROUGE-W/EM, thấp hơn ExploitGen paper 75,68/70,93. Nguyên nhân phù hợp: dùng microsoft/codebert-base thay FG-CodeBERT, "
         "không có DAPT/TAPT/two-stage, lr/batch khác paper. BLEU-4 dùng NLTK smoothing method4, chỉ so tương đối.")

# ============================================================================ 08 RQ1 chart
s = base_slide("Kết quả RQ1", "Bức tranh tổng thể: 8 mô hình × 2 ngôn ngữ × 3 độ đo", 8)
image_fit(s, "fig_rq1_metrics.png", 0.45, 1.30, 8.65, 5.55)
card(s, 9.35, 1.45, 3.45, 1.75, "Nhìn nhanh", [
    "Assembly: ExploitGen gốc > self > baselines",
    "Python: self thứ hai BLEU-4, thứ tư ROUGE-W/EM",
    "EM thấp hơn paper do cấu hình huấn luyện"], accent=TEAL, body_size=10.8)
card(s, 9.35, 3.35, 3.45, 1.65, "Vì sao chọn Python?", [
    "Ngôn ngữ phổ biến của PoC hiện đại",
    "Đủ dài để đánh giá sinh mã",
    "Dùng lại cho Hướng A (CVE mới)"], accent=BLUE, body_size=10.8)
card(s, 9.35, 5.15, 3.45, 1.55, "Tái lập", [
    "`metrics_rq1.py` tái lập đúng tệp đã lưu",
    "Lệnh đầy đủ ở Phụ lục A báo cáo"], accent=ORANGE, body_size=10.5)
notes(s, "Biểu đồ tổng hợp toàn bộ kết quả RQ1. Điểm đáng chú ý: trên Assembly mô hình nhóm xếp sau ExploitGen gốc ở cả 3 độ đo; "
         "trên Python mô hình nhóm thứ hai BLEU-4 nhưng thứ tư ROUGE-W/EM, thấp hơn paper do thiếu FG-CodeBERT/DAPT/TAPT/two-stage và "
         "siêu tham số khác. Nhóm chọn Python làm trọng tâm cho các phần mở rộng CVE mới và LLM benchmark vì Python là ngôn ngữ phổ biến của PoC hiện đại.")

# ============================================================================ 09 Error analysis
s = base_slide("Phân tích lỗi", "Lỗi ở đâu? Token cấu trúc (ASM) vs literal/định danh (PY)", 9)
image_fit(s, "fig_error_analysis.png", 0.45, 1.30, 8.75, 5.1)
card(s, 9.40, 1.35, 3.38, 2.15, "Assembly — 136/305 sai", [
    "Thiếu token 27,9% · thừa token 22,8%",
    "Sai thanh ghi 19,1% · sai nhảy 9,6%",
    "Cặp: `shellcode→port` 9, `ecx→eax` 5",
    "EM token 55,41% vs pipeline 55,08%"], accent=TEAL, body_size=10.5)
card(s, 9.40, 3.65, 3.38, 2.1, "Python — 168/375 sai", [
    "Sai literal 46,4% · định danh 42,9%",
    "Thiếu token 22,0% · thừa token 12,5%",
    "Cặp: `b→bytes` 10, `( → \\x31` 10",
    "EM token 55,20% vs pipeline 54,67%"], accent=ORANGE, body_size=10.5)
banner(s, 0.55, 6.02, 8.65, 0.70,
       "Gốc rễ: giới hạn 64 token; tokenizer đã pin đúng (tree-sitter 0.21.3 + grammar v0.21.0), còn 22/375 TokenizeFail.",
       fill=LIGHT, bar=RED, size=11.0, bold_prefix="Chú ý:")
notes(s, "Nhóm viết error_analysis.py để phân loại 136 mẫu sai Assembly và 168 mẫu sai Python. Với Assembly, lỗi chủ yếu là token cấu trúc: "
         "thiếu/thừa lệnh, sai thanh ghi, sai nhãn nhảy — do giới hạn 64 token cắt mất shellcode dài. Với Python, lỗi chủ yếu sai literal và định danh: "
         "mô hình sinh đúng khung nhưng chọn sai chuỗi byte hay tên hàm. Tokenizer đã được pin đúng; còn 22/375 snippet fallback giữ nguyên chuỗi gốc, "
         "nên EM pipeline 54,67% thấp hơn EM token 55,20% đúng 2 mẫu.")

# ============================================================================ 10 Findings
s = base_slide("Tái lập trung thực", "4 phát hiện kỹ thuật khi tái lập & cách xử lý", 10)
cards = [
    ("01", "Hard-code CUDA", "`model.py` có 3 chỗ gọi `torch.cuda` (tensor zero, `Beam.tt`, `torch.load`). PyTorch local chỉ CPU.", "Sửa dùng `device` của encoder → beam search & demo chạy CPU.", RED),
    ("02", "Tokenizer lệch phiên bản", "`clean_code_python` gọi code_tokenize 0.2.1 + tree_sitter 0.26.0 → AttributeError, fallback âm thầm.", "Pin tree-sitter 0.21.3 + grammar v0.21.0; đếm TokenizeFail; self Python 73,45/70,69/54,67.", ORANGE),
    ("03", "Thiếu loader & sai thứ tự metric", "Repo gốc thiếu `utils/__init__.py`; `model.py` gọi `evaluate_list` ngược chiều.", "Viết lại loader + `train_exploitgen.py` CLI; sửa `evaluate_list(hyp, ref)`; thêm `decanonicalize_batch.py`.", BLUE),
    ("04", "Chặn ablation RQ4–RQ6", "Residual viết cứng ở `model.py`; script cố định `layer_attention=fusion=l2_norm=True`.", "Ghi nhận giới hạn; đề xuất cờ `--no_*` cho hướng phát triển.", TEAL),
]
for i, (num, title, prob, fix, col) in enumerate(cards):
    x = 0.55 + (i % 2) * 6.17; y = 1.42 + (i // 2) * 2.30
    rect(s, x, y, 6.06, 2.12, fill=LIGHT, line=BORDER, lw=0.75)
    rect(s, x, y, 0.72, 2.12, fill=col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.08, y + 0.62, 0.58, 0.5, num, size=22, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    textbox(s, x + 0.88, y + 0.12, 5.0, 0.35, title, size=14.5, bold=True, color=NAVY)
    textbox(s, x + 0.88, y + 0.52, 5.02, 0.72, prob, size=10.8, color=INK)
    tb = slide_rich_pending = None
    rect(s, x + 0.88, y + 1.32, 4.98, 0.66, fill=WHITE, line=BORDER, lw=0.6, radius=0.06)
    textbox(s, x + 0.98, y + 1.37, 4.8, 0.58, "→ " + fix, size=10.2, color=BLUE_D if False else BLUE)
banner(s, 0.55, 6.15, 12.23, 0.62,
       "Mọi số liệu trong báo cáo đều có tệp nguồn trong `result/` và lệnh tái lập; không dùng demo mô phỏng regex như file demo cũ.",
       fill=PALE_ORANGE, bar=ORANGE, size=11.8, bold_prefix="Nguyên tắc:")
notes(s, "Bốn phát hiện quan trọng khi tái lập. Một: model.py hard-code CUDA ba chỗ, nhóm đã sửa để inference CPU chạy được. "
         "Hai: code_tokenize 0.2.1 không tương thích tree_sitter 0.26.0, nhóm pin lại tree-sitter 0.21.3 + grammar v0.21.0, "
         "đếm TokenizeFail và sửa số self Python lên 73,45/70,69/54,67. "
         "Ba: repo gốc thiếu loader/script train, model.py gọi evaluate_list ngược chiều; nhóm viết lại và thêm decanonicalize_batch.py. "
         "Bốn: residual bị hard-code và script train cố định các cờ kiến trúc, nên ablation RQ4–RQ6 chưa thể chạy — lý do kỹ thuật rõ ràng. "
         "Mọi số liệu trong báo cáo đều có file nguồn và lệnh tái lập.")

# ============================================================================ 11 Hướng A dataset
s = base_slide("TC4 · Hướng A", "Bộ dữ liệu CVE mới 2024–2026 từ Exploit-DB (N = 30)", 11)
image_fit(s, "fig_cve_stats.png", 0.45, 1.32, 8.1, 3.55)
card(s, 8.75, 1.35, 4.03, 3.5, "Thiết kế thu thập", [
    "`collect_cve.py`: Exploit-DB `files_exploits.csv` → lọc `.py` + CVE + ngày ≥ 2024",
    "Phân nhóm theo năm CVE-ID: **15 / 10 / 5** (2026/2025/2024)",
    "Metadata từ **CVE Services API**: mô tả + tiêu đề (29/30)",
    "PoC tải từ GitLab Exploit-DB; lưu 30 tệp gốc + `stats.json`",
    "Canonicalize 30/30; roundtrip **0,9776** (26/30 ≥ 0,95)"], accent=TEAL, body_size=10.3, fill=LIGHT)
banner(s, 0.55, 5.05, 12.23, 0.72,
       "25/30 mẫu thuộc 2025–2026; ngày công bố PoC: 30-04-2026 → 11-11-2026. Bỏ hẳn CVE 2023 (quá cũ theo yêu cầu).",
       fill=PALE_ORANGE, bar=ORANGE, size=12.5, bold_prefix="Độ mới:")
banner(s, 0.55, 5.95, 12.23, 0.70,
       "Độ dài mã: nhỏ nhất 1.640 · trung vị **5.988** · lớn nhất 17.916 ký tự — lớn hơn ~2 bậc so với tập in-domain.",
       fill=LIGHT, bar=BLUE, size=12.3, bold_prefix="Độ dài:")
notes(s, "Hướng A: nhóm thu thập 30 PoC Python thật từ Exploit-DB cho các CVE công bố 2024–2026. Yêu cầu của bạn là tránh dữ liệu quá cũ nên nhóm ưu tiên: "
         "15 mẫu năm 2026, 10 mẫu 2025, 5 mẫu 2024; ngày công bố PoC từ tháng 4 đến tháng 11 năm 2026. "
         "Mỗi mẫu có tiêu đề, mô tả CVE lấy từ CVE Services API, PoC gốc và mã canonical. Canonicalization thành công 30/30, roundtrip similarity trung bình 0,9776. "
         "Độ dài mã trung vị 5.988 ký tự — lớn hơn nhiều so với dữ liệu huấn luyện, mở ra câu hỏi về domain shift.")

# ============================================================================ 12 Hướng A domain shift
s = base_slide("TC4 · Hướng A", "Domain shift & đánh giá zero-shot: mô hình không tổng quát hóa", 12)
image_fit(s, "fig_domain_shift.png", 0.45, 1.32, 8.15, 3.55)
rows = [["Chỉ số zero-shot (30 CVE)", "Giá trị"],
        ["BLEU-4 (canonical vs `temp_code`)", "0,00%"], ["ROUGE-W", "0,12%"],
        ["EM", "0,00%"], ["Syntax-valid (`ast.parse`)", "40,0% (12/30)"], ["Thời gian CPU (beam 2)", "60,1 giây"]]
add_table(s, 8.80, 1.38, 3.98, ["Chỉ số zero-shot (30 CVE)", "Giá trị"], rows[1:], [2.55, 1.45],
          row_h=0.42, font_size=10.8, header_size=10)
banner(s, 0.55, 5.05, 12.23, 0.77,
       "Mã canonical **512 token (median)** — 100% vượt giới hạn 64 token; test Python chỉ 3,5%.",
       fill=PALE_ORANGE, bar=RED, size=13.5, bold_prefix="Domain shift:")
code_box(s, 0.55, 5.95, 12.23, 0.86,
         "CVE-2026-59726  canonical: return var0 . var3 var4 var5        → decanon: return Ruflo.Bridge 'RufRoot' Unauthenticated\n"
         "CVE-2026-87902  canonical: var0.var1(var2, var3)               → decanon: WordPress.7.0.2(Path, Travesal)",
         size=10.3)
notes(s, "Đây là phát hiện quan trọng của Hướng A. Về phân phối, mô tả tự nhiên của CVE dài tương đương dữ liệu train, "
         "nhưng mã PoC trung vị tới 512 token, trong khi giới hạn mô hình chỉ 64 token — 100% mẫu vượt ngưỡng, so với 3,5% ở test Python. "
         "Khi chạy zero-shot trên 30 CVE: BLEU-4 gần 0, ROUGE-W 0,12, EM 0, syntax-valid 40%. "
         "Ví dụ output như return Ruflo.Bridge 'RufRoot' Unauthenticated hay WordPress.7.0.2(Path, Travesal) cho thấy mô hình nhại lại tên sản phẩm trong mô tả chứ không sinh thao tác khai thác. "
         "Kết luận trung thực: ExploitGen không tổng quát hóa tự động sang PoC CVE dài; bộ dữ liệu là benchmark OOD giá trị cho hướng hybrid.")

# ============================================================================ 13 Hướng B1
s = base_slide("TC4 · Hướng B1", "LLM zero-shot (DeepSeek V4.1 Flash) vs ExploitGen", 13)
image_fit(s, "fig_llm_benchmark.png", 0.45, 1.30, 8.55, 5.0)
card(s, 9.20, 1.35, 3.58, 1.95, "Thiết kế benchmark", [
    "DeepSeek V4.1 Flash qua OpenCode subagent",
    "**Zero-shot, 1 lượt, không tool, không few-shot**",
    "30 CVE mới + 50 mẫu Python test (seed 42)"], accent=ORANGE, body_size=10.2, fill=PALE_ORANGE)
card(s, 9.20, 3.42, 3.58, 2.0, "Python-50: trộn lẫn", [
    "BLEU-4: self 72,87 vs DS 59,23",
    "ROUGE-W/EM: self 66,29/36,00 vs DS 70,44/58,00",
    "Syntax-valid: 76,0% vs 80,0%"], accent=TEAL, body_size=10.0)
banner(s, 0.55, 6.04, 12.23, 0.66,
       "CVE dài: cả hai gần 0 (EM=0); DS syntax-valid 100% vs 40%. 22/30 ref và 7/30 pred fallback tokenizer.",
       fill=LIGHT, bar=RED, size=11.0, bold_prefix="CVE mới + lưu ý:")
notes(s, "Hướng B1: nhóm dùng DeepSeek V4.1 Flash zero-shot qua subagent, không tool và không few-shot, trên hai tập: 30 CVE mới và 50 mẫu Python test chọn theo seed 42. "
         "Kết quả thẳng thắn: trên Python snippet ngắn kết quả trộn lẫn — ExploitGen cao hơn BLEU-4 (72,87 vs 59,23) nhưng thấp hơn ROUGE-W/EM (66,29/36,00 vs 70,44/58,00) và syntax-valid (76% vs 80%). "
         "Cần thận trọng: 50/375 mẫu là tập con, và LLM có nguy cơ đã thấy dữ liệu công khai khi pretraining. "
         "Trên CVE dài, cả hai đều gần 0 về trùng khớp bề mặt, nhưng LLM sinh script hoàn chỉnh hơn nhiều (100% syntax-valid, 1.234,8 ký tự so với 40% và tối đa 64 token).")

# ============================================================================ 14 Hướng B2
s = base_slide("TC4 · Hướng B2", "Validator hai lớp: kiểm tra cú pháp tĩnh + sandbox cô lập", 14)
image_fit(s, "fig_validator.png", 0.45, 1.32, 8.2, 3.7)
card(s, 8.85, 1.35, 3.93, 1.7, "Kết quả kiểm tra cú pháp", [
    "Python: **288/375 = 76,8%**",
    "Assembly: **171/305 = 56,07%** (đầu ra là fragment + `varN`, `\\n`)",
    "23,2% mã Python không parse được"], accent=TEAL, body_size=10.5)
card(s, 8.85, 3.20, 3.93, 1.85, "Lớp sandbox (tuỳ chọn)", [
    "subprocess cô lập, timeout 5 s, TEMP/TMP riêng",
    "Docker tuỳ chọn: `--network none --memory 256m --cap-drop ALL`",
    "Máy local có `docker.exe` nhưng chưa kiểm chứng runtime"], accent=BLUE, body_size=10.3)
banner(s, 0.55, 5.20, 12.23, 0.78,
       "Từ chối mã sai cú pháp ngay lập tức; ước lượng ~22,5% mẫu Assembly sai hoàn toàn về mặt cú pháp (phần còn lại có thể là fragment hợp lệ).",
       fill=LIGHT, bar=ORANGE, size=12.2, bold_prefix="Giá trị thực tiễn:")
code_box(s, 0.55, 6.15, 12.23, 0.66,
         "from validator import validate   →   res = validate('python', code, execute=False, timeout=5)   →   res['static']['syntax_ok']",
         size=11)
notes(s, "Hướng B2 là validator hai lớp. Lớp tĩnh luôn chạy: Python dùng ast.parse, Assembly dùng nasm -f bin với heuristic fallback. "
         "Kết quả trên mã sinh: Python 288/375 đạt 76,8%; Assembly 171/305 đạt 56,07% — nhưng cần giải thích công bằng rằng đầu ra Assembly là các fragment còn chứa placeholder varN và literal \\n nên bị nasm từ chối vì cấu trúc. "
         "Lớp sandbox tuỳ chọn chạy subprocess với timeout 5 giây và thư mục tạm riêng; chế độ Docker có code nhưng runtime chưa được xác minh trên máy. "
         "Validator hữu ích để lọc mã sai cú pháp ngay trong demo và là một tín hiệu đánh giá bổ sung ngoài BLEU/ROUGE.")

# ============================================================================ 15 Demo
s = base_slide("Demo", "Ứng dụng Streamlit: 6 tab, chạy local trên CPU không cần GPU", 15)
tabs = [
    ("🚀", "Sinh mã", "Nhập mô tả NL hoặc chọn mẫu → temp_nl, slot map, temp_code → decanonicalize + validator", TEAL),
    ("🗂️", "Slot Map / Canonical", "Minh họa canonicalize thật bằng OurCanonical: mô tả & mã gốc → template + slot map", BLUE),
    ("📊", "RQ1 & Phân tích lỗi", "Bảng 8 mô hình × 3 độ đo cho 2 ngôn ngữ; nhóm lỗi, cặp thay thế, ví dụ đúng/sai", ORANGE),
    ("✅", "Validator", "Dán mã hoặc chọn mẫu; ast.parse/nasm; tuỳ chọn chạy sandbox + timeout", GREEN),
    ("🧪", "CVE mới 2024–2026", "Domain shift, chọn CVE xem metadata + PoC gốc; sinh zero-shot và kiểm tra cú pháp", RGBColor(0x7C, 0x3A, 0xED)),
    ("🤖", "LLM Benchmark", "Bảng so sánh DeepSeek V4.1 Flash vs ExploitGen trên CVE và Python-50", RED),
]
for i, (icon, title, desc, col) in enumerate(tabs):
    x = 0.55 + (i % 3) * 4.13; y = 1.42 + (i // 3) * 2.35
    rect(s, x, y, 3.98, 2.12, fill=LIGHT, line=BORDER, lw=0.75)
    rect(s, x, y, 3.98, 0.09, fill=col, shape=MSO_SHAPE.RECTANGLE)
    textbox(s, x + 0.18, y + 0.20, 0.55, 0.45, icon, size=20)
    textbox(s, x + 0.72, y + 0.23, 3.1, 0.38, title, size=14.5, bold=True, color=NAVY)
    textbox(s, x + 0.18, y + 0.74, 3.62, 1.25, desc, size=11.3, color=INK, spacing=1.1)
banner(s, 0.55, 6.25, 12.23, 0.62,
       "AppTest: 6 tab · 5 bảng · 0 exception  |  Smoke: Assembly mẫu 0 → `_start :`; Python mẫu 0 → `bad_chars = '\\x0a\\x00\\x0d'` (khớp GT)",
       fill=WHITE, bar=GREEN, size=11.2, bold_prefix="Kiểm thử:")
notes(s, "Demo là ứng dụng Streamlit sáu tab chạy cục bộ trên CPU nhờ patch CUDA. Tab 1 sinh mã từ mô tả người dùng nhập hoặc mẫu chọn sẵn; "
         "tab 2 minh họa canonicalization bằng OurCanonical thật; tab 3 hiển thị bảng RQ1 và phân tích lỗi; tab 4 là validator; "
         "tab 5 là dữ liệu CVE 2024–2026 với chức năng chọn CVE và sinh zero-shot; tab 6 là kết quả LLM benchmark. "
         "Kiểm thử AppTest cho 6 tab, 5 bảng, 0 exception. Smoke test cho Assembly mẫu 0 ra nhãn _start, Python mẫu 0 ra đúng câu lệnh ground truth. "
         "Lệnh chạy: streamlit run app.py trong thư mục ExploitGen.")

# ============================================================================ 16 Hạn chế & hướng phát triển
s = base_slide("Tổng kết", "Hạn chế và hướng phát triển", 16)
card(s, 0.55, 1.42, 6.0, 5.15, "Hạn chế (nêu trung thực)", [
    "Chưa tái hiện trọn vẹn **RQ2–RQ6** (human eval, ablation, APT/TST; ngân sách GPU ≥16–26h)",
    "6 baseline lấy từ `post_result` của bài báo, chưa huấn luyện lại",
    "Không có log loss/ppl; dùng codebert-base thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage, lr/batch khác paper",
    "Giới hạn 64 token → thất bại trên PoC CVE dài",
    "BLEU-4 là NLTK nhóm tự tính; EM Python 54,67% vs token 55,20% (22/375 TokenizeFail)",
    "Validator dừng ở cú pháp; Docker runtime chưa kiểm chứng; assembly đầu ra là fragment",
    "LLM benchmark: 1 LLM, 80 mẫu, nguy cơ contamination pretraining; bộ CVE 30 mẫu; chưa có human evaluation"],
    accent=RED, body_size=11.0, fill=RGBColor(0xFE, 0xF2, 0xF2))
card(s, 6.77, 1.42, 6.01, 5.15, "Hướng phát triển", [
    "Hoàn thiện **RQ2–RQ6**: thêm cờ `--input_format`, `--no_attention`, `--no_fusion`, `--no_l2_norm`; chạy ablation, APT/TST, human eval",
    "**Hybrid LLM + template + validator**: LLM sinh mã dài, template giữ cấu trúc, validator lọc",
    "Mở rộng `max_length` 256–512; huấn luyện thêm trên dữ liệu PoC dài",
    "Chuẩn đánh giá: CodeBLEU, pass@k thực thi sandbox, **human evaluation** theo rubric",
    "So sánh nhiều LLM (mở/đóng, API/local), few-shot & template prompting",
    "Tự động theo dõi Exploit-DB/CVE; mở rộng Python, PHP, TypeScript, C; kiểm chứng Docker sandbox thực tế"], accent=GREEN, body_size=11.0)
notes(s, "Nhóm nhấn mạnh các hạn chế: RQ2–RQ6 chưa trọn vẹn do thiếu cờ ablation và ngân sách GPU; 6 baseline không huấn luyện lại mà lấy từ post_result; "
         "cấu hình huấn luyện khác paper (codebert-base thay FG-CodeBERT, thiếu DAPT/TAPT/two-stage, lr/batch khác); "
         "không có log huấn luyện; giới hạn 64 token; BLEU là NLTK nhóm tự tính; validator dừng ở cú pháp; LLM benchmark chỉ một mô hình, 80 mẫu, có nguy cơ contamination; "
         "chưa có human evaluation. Hướng phát triển trọng tâm: hoàn thiện ablation, xây dựng pipeline hybrid LLM–template–validator, mở rộng ngữ cảnh, "
         "bổ sung CodeBLEU và human evaluation, so sánh nhiều LLM, tự động hóa theo dõi CVE.")

# ============================================================================ 17 Kết luận & Q&A
s = prs.slides.add_slide(BLANK)
s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY
rect(s, 0, 0, 0.18, SH, fill=ORANGE, shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.85, 0.80, 11.8, 0.35, "KẾT LUẬN", size=14, color=ORANGE, bold=True)
textbox(s, 0.85, 1.22, 11.8, 0.85, "Ba thông điệp nhóm mang về", size=34, color=WHITE, bold=True)
msgs = [
    ("01", "RQ1 tái hiện có kiểm chứng", "Assembly #2 BLEU/ROUGE nhưng #3 EM; Python #2 BLEU-4 nhưng #4 ROUGE-W/EM, thấp hơn paper do thiếu FG-CodeBERT/DAPT/TAPT/two-stage."),
    ("02", "Giới hạn nằm ở dữ liệu & ngữ cảnh", "CVE mới dài gấp ~46× về token và vượt 64 token: ExploitGen zero-shot thất bại (EM=0). Python-50 trộn lẫn giữa self và LLM; CVE dài cả hai EM=0."),
    ("03", "Giá trị nằm ở hệ sinh thái", "Bộ CVE 2024–2026, validator 2 lớp, LLM benchmark và demo Streamlit 6 tab — nền tảng cho hướng hybrid có trách nhiệm."),
]
for i, (num, title, body) in enumerate(msgs):
    x = 0.85 + i * 3.98
    rect(s, x, 2.45, 3.78, 2.35, fill=RGBColor(0x13, 0x33, 0x5C), line=RGBColor(0x2D, 0x4E, 0x78), lw=1)
    textbox(s, x + 0.25, 2.60, 1.2, 0.5, num, size=22, color=ORANGE, bold=True)
    textbox(s, x + 0.25, 3.15, 3.3, 0.55, title, size=15, color=WHITE, bold=True)
    textbox(s, x + 0.25, 3.75, 3.3, 0.95, body, size=10.5, color=RGBColor(0xCB, 0xD5, 0xE1), spacing=1.08)
textbox(s, 0.85, 5.25, 11.5, 0.65, "Nhóm 04 xin chân thành cảm ơn thầy Phan Thế Duy và các bạn đã lắng nghe!",
        size=18, color=WHITE, bold=True)
textbox(s, 0.85, 5.95, 11.5, 0.4, "Q & A  —  Sẵn sàng nhận câu hỏi và phản biện", size=15, color=ORANGE, bold=True)
rect(s, 0.85, 6.55, 11.5, 0.015, fill=RGBColor(0x2D, 0x4E, 0x78), shape=MSO_SHAPE.RECTANGLE)
textbox(s, 0.85, 6.70, 11.5, 0.35, "GitHub: github.com/HLong145/NT521_project  ·  D:\\Study\\NT521_LTAT\\project\\NT521_project",
        size=10, color=RGBColor(0x94, 0xA3, 0xB8))
notes(s, "Kết luận ba điểm: một, nhóm tái hiện RQ1 có kiểm chứng: Assembly xếp thứ hai BLEU/ROUGE nhưng thứ ba EM; Python thứ hai BLEU-4 nhưng thứ tư ROUGE-W/EM, thấp hơn paper do thiếu FG-CodeBERT/DAPT/TAPT/two-stage. "
         "Hai, giới hạn nằm ở dữ liệu và ngữ cảnh: PoC CVE mới dài gấp ~46 lần về token, vượt 64 token, khiến ExploitGen zero-shot thất bại; trên Python-50 kết quả trộn lẫn giữa self và LLM, còn CVE dài cả hai EM=0. "
         "Ba, giá trị của đồ án nằm ở hệ sinh thái: bộ CVE 2024–2026, validator hai lớp, LLM benchmark và app demo sáu tab. "
         "Nhóm xin cảm ơn và sẵn sàng trả lời câu hỏi — đặc biệt câu hỏi về RQ2–RQ6, provenance số liệu và contamination của LLM đã được chuẩn bị trong kịch bản Q&A.")

prs.save(OUT)
print("Saved:", OUT, "| slides:", len(prs.slides))
