# -*- coding: utf-8 -*-
"""Phần 1 báo cáo: bìa, tóm tắt, mục lục, chương 1, chương 2."""
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from report_lib import (Report, MEMBERS, NAVY, BLUE, TEAL, GREY, WHITE, DARK, FONT,
                        _set_font, _shade_cell, _shade_paragraph, _cell_margins, add_rich)


def _line(doc, text, size=13, bold=False, color=DARK, space_after=2, italic=False):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after); p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text); _set_font(r, FONT, size, bold, italic, color)
    return p


def _hrule(doc, color="0B2545", size="12", space_after=8):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    pPr = p._p.get_or_add_pPr(); pbdr = OxmlElement("w:pBdr"); b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single"); b.set(qn("w:sz"), size); b.set(qn("w:space"), "1"); b.set(qn("w:color"), color)
    pbdr.append(b); pPr.append(pbdr)


def cover(R: Report):
    doc = R.doc
    doc.add_paragraph().paragraph_format.space_after = Pt(10)
    _line(doc, "ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH", 13, True, NAVY, 2)
    _line(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ THÔNG TIN", 15, True, NAVY, 4)
    _hrule(doc, "0B2545", "12", 12)
    _line(doc, "BÁO CÁO ĐỒ ÁN CUỐI KỲ", 15, True, BLUE, 4)
    _line(doc, "Môn học: NT521 – Lập trình an toàn", 14, False, DARK, 2)
    _line(doc, "Học kỳ 1, năm học 2026–2027", 12.5, False, GREY, 18)

    # Khung tiêu đề
    t = doc.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.rows[0].cells[0]; _shade_cell(c, "0B2545"); _cell_margins(c, 220, 220, 240, 240)
    p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6); p.paragraph_format.line_spacing = 1.25
    r = p.add_run("TÁI HIỆN VÀ MỞ RỘNG PHƯƠNG PHÁP EXPLOITGEN: "
                  "SINH MÃ KHAI THÁC DỰA TRÊN CODEBERT VỚI TEMPLATE AUGMENTATION")
    _set_font(r, FONT, 17, True, False, WHITE)
    p2 = c.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(0); p2.paragraph_format.line_spacing = 1.2
    r = p2.add_run("Đối tượng tái hiện: “ExploitGen: Template-augmented exploit code generation "
                   "based on CodeBERT”, Journal of Systems and Software, vol. 197 (2023), 111577")
    _set_font(r, FONT, 10.5, False, True, RGBColor(0xCB, 0xD5, 0xE1))
    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    # Thông tin giảng viên + nhóm
    info = doc.add_table(rows=0, cols=2); info.alignment = WD_TABLE_ALIGNMENT.CENTER
    for k, v in [("Giảng viên hướng dẫn:", "TS. Phan Thế Duy"),
                 ("Nhóm thực hiện:", "Nhóm 04")]:
        cells = info.add_row().cells
        for cell, txt, bold, al in ((cells[0], k, True, WD_ALIGN_PARAGRAPH.RIGHT),
                                    (cells[1], v, False, WD_ALIGN_PARAGRAPH.LEFT)):
            p = cell.paragraphs[0]; p.alignment = al; p.paragraph_format.space_after = Pt(3)
            r = p.add_run(txt); _set_font(r, FONT, 12.5, bold, False, NAVY if bold else DARK)
        cells[0].width = Cm(6.0); cells[1].width = Cm(8.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

    # Bảng thành viên
    mt = doc.add_table(rows=1, cols=3); mt.style = "Table Grid"; mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["STT", "Họ và tên", "MSSV"]):
        c = mt.rows[0].cells[i]; _shade_cell(c, "0B2545"); _cell_margins(c, 50, 50, 80, 80)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h); _set_font(r, FONT, 11.5, True, False, WHITE)
    for stt, name, mssv in [(str(i + 1), n, m) for i, (_, n, m) in enumerate(MEMBERS)]:
        cells = mt.add_row().cells
        for i, val in enumerate([stt, name, mssv]):
            _cell_margins(cells[i], 45, 45, 80, 80)
            p = cells[i].paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val); _set_font(r, FONT, 11.5, i == 1, False, DARK)
    for row in mt.rows:
        row.cells[0].width = Cm(1.5); row.cells[1].width = Cm(7.5); row.cells[2].width = Cm(3.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(14)
    _line(doc, "TP. Hồ Chí Minh, tháng 12 năm 2026", 12.5, False, GREY, 2)


def abstract(R: Report):
    R.h1("TÓM TẮT")
    R.p("Mã khai thác (exploit code) là chương trình biến một lỗ hổng phần mềm thành hành vi "
        "chiếm quyền điều khiển hoặc gây từ chối dịch vụ; xây dựng mã này thủ công đòi hỏi cả "
        "hiểu biết về lỗ hổng lẫn kỹ thuật lập trình. Gần đây, các phương pháp học sâu sinh mã "
        "khai thác từ mô tả ngôn ngữ tự nhiên (NL) ra đời để giảm công sức đó, nhưng gặp khoảng "
        "cách ngữ nghĩa giữa NL và mã, đặc biệt với tên định danh, chuỗi ký tự và cấu trúc câu "
        "lệnh. Bài báo ExploitGen (Journal of Systems and Software, 2023) đề xuất kỹ thuật "
        "template-based canonicalization kết hợp mô hình dựa trên CodeBERT có hai nhánh mã hóa, "
        "cơ chế chú ý ngữ nghĩa 12 lớp, fusion và residual connection.")
    R.p("Đồ án này tái hiện có kiểm chứng thực nghiệm chính (RQ1) của ExploitGen trên hai ngôn "
        "ngữ Assembly và Python: nhóm dựng lại bộ đọc dữ liệu còn thiếu, huấn luyện mô hình trên "
        "Google Colab, lấy số liệu đánh giá BLEU-4, ROUGE-W, Exact Match (EM) trên tập test và so "
        "sánh với 6 mô hình baseline và ExploitGen trong bài báo. Bảy dòng của tác giả (6 baseline "
        "cùng ExploitGen) được nhóm tính lại từ `post_result` của tác giả với reference "
        "`test.csv` cột `raw_code` theo đúng protocol Paper Table 4: ROUGE-W/EM dùng "
        "`utils.eval.evaluate_list` của repo gốc, còn BLEU-4 dùng trung bình `nltk.sentence_bleu` "
        "theo từng câu trên chuỗi ký tự (smoothing method1). Cả ba độ đo khớp Paper Table 4 ở mức "
        "làm tròn, riêng dòng CodeGPT lệch nhỏ do khác biệt dự đoán/phiên bản NLTK; kiểm định "
        "Wilcoxon paired (Paper Table 6) cũng được chạy lại và cho p-value khớp paper. Kết quả mô "
        "hình do nhóm tự huấn luyện (đánh giá đúng pipeline: decanonicalize → `clean_code` → so "
        "với `raw_code`) đạt BLEU-4 / ROUGE-W / EM lần lượt 84,01 / 70,54 / 55,08% trên Assembly "
        "(N = 305) và 82,06 / 70,69 / 54,67% trên Python (N = 375). Trên Assembly, mô hình xếp "
        "thứ hai ở BLEU-4/ROUGE-W và thứ ba ở EM (sau ExploitGen của bài báo 66,89% và "
        "CodeGPT_Adapted 61,31%); trên Python, mô hình xếp thứ tư ở cả ba độ đo, thấp hơn "
        "ExploitGen của paper (91,27 / 75,68 / 70,93) và các baseline CodeBERT/CodeGPT_Adapted; "
        "mức thấp hơn này có thể liên quan tới việc nhóm dùng "
        "`microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT/two-stage training và "
        "siêu tham số lr/batch khác paper (chưa ablation riêng từng yếu tố). Nhóm cũng bổ sung phân tích lỗi theo loại token, "
        "phát hiện và khắc phục lỗi mã hóa cứng CUDA khi suy luận trên CPU, sửa thứ tự tham số "
        "`evaluate_list` trong `model.py`. Ngoài RQ1, nhóm hoàn thành RQ2 ở mức kiểm tra cú "
        "pháp tự động (không human review): mã sinh ra đạt 93,87% Python và 92,79% Assembly "
        "(fragment-tolerant; strict 76,80%/69,84%), nhưng đây là metric yếu không đo ngữ nghĩa. "
        "RQ3 được phân tích theo bucket độ dài in-domain: Spearman ρ giữa độ dài và ROUGE-W đều "
        "âm (ExploitGen từ −0,439 đến −0,683), nhất quán xu hướng bài báo nhưng nhóm dài có rất "
        "ít mẫu nên chỉ mang tính mô tả. Các phần chưa thực hiện là RQ4–RQ6 (ablation định dạng "
        "đầu vào, semantic attention/fusion, adaptive pretraining/two-stage) và phần ngữ nghĩa "
        "của RQ2.")
    R.p("Phần mở rộng (Tiêu chí 4) gồm: (i) thu thập 30 mẫu PoC Python thật từ Exploit-DB cho "
        "CVE công bố 2024–2026 (ưu tiên 2025–2026) và đánh giá tổng quát hóa zero-shot; (ii) "
        "benchmark LLM DeepSeek V4.1 Flash zero-shot trên cùng dữ liệu CVE và 50 mẫu Python; "
        "(iii) xây dựng validator hai lớp (cú pháp tĩnh + sandbox cô lập) và (iv) ứng dụng demo "
        "Streamlit sáu tab bao gồm sinh mã, slot map, kết quả RQ1, phân tích lỗi, CVE mới và "
        "LLM benchmark. Kết quả cho thấy ExploitGen không tổng quát hóa tự động sang PoC CVE dài "
        "(100% mã vượt 64 token, EM = 0%, syntax-valid 40%), còn trên snippet Python ngắn DeepSeek "
        "zero-shot vượt mô hình tự huấn luyện ở cả bốn chỉ số (90,14 / 70,44 / 58,00 so với "
        "77,64 / 66,29 / 36,00 BLEU-4/ROUGE-W/EM; syntax-valid 80% so với 76%). Trên 30 CVE dài, "
        "DeepSeek gần 0 về so khớp bề mặt (6,64 / 1,85 / 0,00) nhưng syntax-valid 100% (30/30). "
        "Các phát hiện này là luận cứ "
        "trung thực về giới hạn miền áp dụng của phương pháp và định hướng phát triển hybrid "
        "LLM – template – validator.")
    p = R.doc.add_paragraph(); p.paragraph_format.space_before = Pt(8)
    add_rich(p, "**Từ khóa:** ExploitGen, CodeBERT, template canonicalization, sinh mã khai thác, "
                "BLEU-4, ROUGE-W, LLM benchmark, CVE, sandbox validation.", size=12.5)

    # Tuyên bố liêm chính
    R.h1("TUYÊN BỐ LIÊM CHÍNH HỌC THUẬT")
    R.p("Nhóm 04 thực hiện đồ án trên tinh thần tái hiện khoa học trung thực và phục vụ mục đích "
        "nghiên cứu – học tập. Các nội dung sau được tuyên bố rõ ràng:")
    R.bullets([
        "**Tác phẩm tái hiện:** bài báo và mã nguồn gốc ExploitGen (Yang và cộng sự, JSS 2023; "
        "kho mã NTDXYG/ExploitGen). Nhóm không nhận là của mình thuật toán, kiến trúc mô hình hay "
        "bộ dữ liệu gốc; các dòng baseline trong bảng RQ1 được nhóm tính lại từ `post_result/` của "
        "tác giả (reference `test.csv` cột `raw_code`) theo đúng protocol Paper Table 4 "
        "(ROUGE-W/EM dùng `utils.eval.evaluate_list`; BLEU-4 dùng `nltk.sentence_bleu` theo câu "
        "trên chuỗi ký tự, smoothing method1), khớp Table 4 ở mức làm tròn.",
        "**Phần do nhóm thực hiện:** dựng lại bộ đọc dữ liệu còn thiếu (`utils/__init__.py`), "
        "script huấn luyện/đánh giá (`train_exploitgen.py`, `metrics_rq1.py`), huấn luyện checkpoint "
        "trên Google Colab, sửa lỗi suy luận CPU, phân tích lỗi (`error_analysis.py`), thu thập bộ "
        "CVE 2024–2026 (`collect_cve.py`), đánh giá domain shift (`eval_cve_new.py`), benchmark LLM "
        "(`llm_benchmark.py`), validator (`validator.py`) và ứng dụng Streamlit (`app.py`).",
        "**Không sử dụng số liệu chưa kiểm chứng:** mọi con số trong báo cáo đều có file sinh ra "
        "trong kho mã (`result/*.csv`, `result/*.json`) và lệnh tái lập ở Phụ lục A.",
        "**Mã khai thác chỉ dùng cho học tập:** các PoC CVE được dùng làm dữ liệu đánh giá mô hình "
        "trong môi trường học thuật, không được phát tán nhằm gây hại hệ thống thật.",
    ])

    R.h1("MỤC LỤC")
    R.toc()
    R.page_break()
    R.h1("DANH MỤC TỪ VIẾT TẮT & DANH MỤC HÌNH – BẢNG", new_page=False)
    R.table(["Từ viết tắt", "Diễn giải"],
            [["NL", "Ngôn ngữ tự nhiên (natural language)"],
             ["PoC", "Proof-of-Concept — mã chứng minh lỗ hổng"],
             ["RQ1–RQ6", "Sáu câu hỏi nghiên cứu của bài báo ExploitGen"],
             ["EM", "Exact Match — tỷ lệ mã sinh ra khớp tuyệt đối mã tham chiếu"],
             ["BLEU-4", "Bilingual Evaluation Understudy (4-gram), đo trùng khớp n-gram"],
             ["ROUGE-W", "ROUGE với trọng số khoảng cách (weighted LCS)"],
             ["OOD", "Out-of-Distribution — ngoài phân phối huấn luyện"],
             ["CVE", "Common Vulnerabilities and Exposures"],
             ["BPE", "Byte-Pair Encoding — tokenizer của CodeBERT"],
             ["TC1–TC4", "Bốn tiêu chí đánh giá đồ án của môn học"]],
            "Các từ viết tắt được sử dụng trong báo cáo.", widths=[3.2, 9.5], font_size=10.5, numbered=False)
    R.table(["Ký hiệu", "Tên đầy đủ / nội dung"],
            [["Hình 2.1", "Framework of ExploitGen — trích nguyên Fig. 2 từ bài báo gốc [1]"],
             ["Hình 2.2", "Kiến trúc mô hình chi tiết — trích nguyên Fig. 5 từ bài báo gốc [1]"],
             ["Hình 3.1", "So sánh BLEU-4 / ROUGE-W / EM của 8 mô hình trên Assembly và Python"],
             ["Hình 3.2", "Phân bố nhóm lỗi của ExploitGen tự huấn luyện"],
             ["Hình 3.3", "RQ2 (tự động): tỷ lệ syntax-valid của 8 mô hình và mã tham chiếu"],
             ["Hình 3.4", "RQ3: ROUGE-W theo bucket độ dài NL và mã"],
             ["Hình 4.1", "Thống kê bộ dữ liệu 30 CVE 2024–2026"],
             ["Hình 4.2", "Domain shift về độ dài mã giữa tập trong phân phối và CVE mới"],
             ["Hình 4.3", "Kết quả benchmark LLM zero-shot DeepSeek V4.1 Flash"],
             ["Hình 4.4", "Kiến trúc validator hai lớp và tỷ lệ cú pháp hợp lệ"]],
            "Danh mục hình vẽ trong báo cáo.", widths=[2.2, 11.5], font_size=10.5, numbered=False)
    R.table(["Bảng", "Nội dung"],
            [["Bảng 1.1", "Đối chiếu mục tiêu và kết quả đạt được"],
             ["Bảng 2.1", "Tóm tắt sáu câu hỏi nghiên cứu của ExploitGen"],
             ["Bảng 2.2", "Phân tích ưu và nhược điểm của phương pháp ExploitGen"],
             ["Bảng 3.1–3.2", "Môi trường thực nghiệm và thống kê bộ dữ liệu"],
             ["Bảng 3.3–3.5", "Kết quả RQ1 cho Assembly, Python và đối chiếu Paper Table 4"],
             ["Bảng 3.6", "Kiểm định Wilcoxon RQ1 (18 test chính + 18 self, đối chiếu Table 6)"],
             ["Bảng 3.7–3.8", "Phân loại lỗi của ExploitGen tự huấn luyện"],
             ["Bảng 3.9", "Các phát hiện kỹ thuật khi tái lập và cách khắc phục"],
             ["Bảng 3.10–3.11", "RQ2 (tự động): tỷ lệ syntax-valid trên Assembly và Python"],
             ["Bảng 3.12–3.13", "RQ3: ROUGE-W nhóm ngắn/dài và tương quan Spearman"],
             ["Bảng 4.1–4.7", "Kết quả bốn phần mở rộng TC4"],
             ["Bảng 5.1–5.2", "Chức năng sáu tab demo và kết quả kiểm thử"]],
            "Danh mục bảng biểu trong báo cáo.", widths=[2.6, 11.1], font_size=10.5, numbered=False)


def chapter1(R: Report):
    R.h1("CHƯƠNG 1. GIỚI THIỆU")
    R.h2("1.1. Bối cảnh và động lực")
    R.p("An toàn thông tin đang dịch chuyển từ phản ứng thụ động sang tự động hóa: trong chu "
        "trình khai thác lỗ hổng (exploitation), kẻ tấn công có động cơ rất mạnh sinh nhanh mã "
        "khai thác (exploit code) sau khi một CVE được công bố. Một chương trình khai thác phải "
        "kết hợp đúng địa chỉ, thanh ghi, chuỗi shellcode (Assembly) hoặc thư viện, luồng xử lý "
        "(Python), đồng thời phải biên dịch/parse được để thực sự hoạt động. Bởi vậy, sinh mã "
        "khai thác từ mô tả ngôn ngữ tự nhiên là bài toán khó hơn sinh mã thông thường, vì dữ "
        "liệu có cả mô tả tự nhiên lẫn mã máy/ngôn ngữ cấp thấp.")
    R.p("Các mô hình chuỗi-mã phổ biến trước đây (Seq2Seq, Transformer, CodeBERT/CodeGPT) thường "
        "gặp hai khó khăn: (i) khoảng cách ngữ nghĩa do tên biến, chuỗi ký tự, hằng số trong mô "
        "tả khác với mã sinh ra; (ii) ví dụ trong mô tả NL chứa tên định danh không chắc chắn, "
        "còn mã lại tuân thủ cú pháp rất chặt. ExploitGen [1] giải quyết bằng cách chuẩn hóa mô "
        "tả và mã về một dạng template trung gian chứa các placeholder `varN` (gọi là "
        "`temp_nl`, `temp_code`) kèm bảng ánh xạ slot, rồi dùng mô hình encoder–decoder dựa trên "
        "CodeBERT với hai nhánh mã hóa và cơ chế chú ý ngữ nghĩa nhiều lớp để dự đoán mã canonical; "
        "bước sau cùng khôi phục định danh bằng slot map (decanonicalization).")
    R.p("Đồ án của nhóm lựa chọn tái hiện ExploitGen vì giá trị học thuật của phương pháp — "
        "template canonicalization là ý tưởng mang tính miền (domain-specific) rất rõ ràng, vừa "
        "có thể đánh giá bằng metric tự động, vừa đặt ra câu hỏi về giới hạn áp dụng thực tế khi "
        "đối mặt các PoC CVE mới dài hàng nghìn ký tự.")

    R.h2("1.2. Phát biểu bài toán và mục tiêu")
    R.p("**Bài toán.** Cho mô tả tự nhiên x (tuple thông tin lỗ hổng / hành vi mong muốn), sinh "
        "ra mã khai thác y sao cho y thực hiện hành vi được mô tả và đúng cú pháp ngôn ngữ đích. "
        "Mô hình được huấn luyện trên các cặp (x, y) lấy từ Exploit-DB, và đánh giá khả năng "
        "tổng quát hóa trên tập test in-domain cũng như ngoài phân phối (CVE mới).")
    R.p("**Mục tiêu đồ án:**")
    R.bullets([
        "Tái hiện quy trình tiền xử lý, huấn luyện và đánh giá thực nghiệm RQ1 của ExploitGen "
        "cho hai ngôn ngữ Assembly và Python, với checkpoint do nhóm tự huấn luyện trên Colab.",
        "Đánh giá tái lập được: chạy lại script metric phải cho số liệu khớp với tệp kết quả đã "
        "lưu (baseline từ `post_result` với reference `test.csv` `raw_code` theo đúng protocol "
        "Paper Table 4: ROUGE-W/EM dùng `evaluate_list` của repo gốc, BLEU-4 dùng "
        "`nltk.sentence_bleu` theo câu trên chuỗi ký tự, smoothing method1; kiểm định Wilcoxon "
        "chạy lại khớp Paper Table 6); ghi rõ phần nào tái lập từ tác "
        "giả, phần nào do nhóm tính bổ sung.",
        "Bổ sung các phần mở rộng ở Tiêu chí 4: bộ dữ liệu CVE 2024–2026 (Hướng A), benchmark LLM "
        "zero-shot (Hướng B1), validator cú pháp/sandbox (Hướng B2).",
        "Xây dựng ứng dụng demo Streamlit gồm sinh mã từ mô tả, trực quan hóa slot map, bảng "
        "điểm RQ1, phân tích lỗi và các tab mở rộng; chạy được trên CPU.",
    ])
    R.p("**Phạm vi.** Nhóm tái hiện đầy đủ RQ1, hoàn thành RQ2 ở mức kiểm tra cú pháp tự động "
        "(không human review) và RQ3 ở mức phân tích mô tả in-domain; RQ4–RQ5 (ablation định "
        "dạng đầu vào, semantic attention/fusion) và RQ6 (adaptive pretraining/two-stage) cùng "
        "phần ngữ nghĩa của RQ2 chưa thực hiện (lý do kỹ thuật và ngân sách GPU tại Mục 3.8).")
    R.table(["Mục tiêu", "Kết quả đạt được", "Nơi trình bày"],
            [["Tái hiện RQ1 (6 baseline + ExploitGen tính lại + self, 2 ngôn ngữ, 3 metric)",
              "Hoàn thành; tính lại baseline từ `post_result` theo protocol Paper Table 4 (cả ba độ đo khớp Table 4 ở mức làm tròn, riêng dòng CodeGPT lệch nhỏ), chạy lại Wilcoxon Table 6 và đánh giá self đúng pipeline",
              "Chương 3"],
             ["RQ2 (tự động) — kiểm tra cú pháp",
              "`rq2_syntax.py`: 8 mô hình + reference, 2 ngôn ngữ; self 93,87% Python / 92,79% Assembly (strict 76,80% / 69,84%); không human review, không ngữ nghĩa",
              "Mục 3.6"],
             ["RQ3 — độ dài NL và mã",
              "`rq3_length.py`: ROUGE-W theo bucket 10 token + Spearman; xu hướng giảm nhất quán bài báo, nhóm dài ít mẫu nên chỉ mô tả",
              "Mục 3.7"],
             ["Mã nguồn quy trình huấn luyện/đánh giá",
              "Đủ CLI, notebook Colab, checkpoint; phát hiện & sửa lỗi CUDA khi suy luận CPU",
              "Mục 3.1, 3.5"],
             ["Phân tích lỗi",
              "error_analysis.py: 6 nhóm lỗi Assembly, 5 nhóm lỗi Python, top cặp thay thế",
              "Mục 3.4"],
             ["Hướng A – bộ CVE mới 2024–2026",
              "30 mẫu PoC Python thật; canonicalize 30/30; roundtrip trung bình 0,9776; đánh giá domain shift & zero-shot",
              "Mục 4.1"],
             ["Hướng B1 – LLM benchmark",
              "DeepSeek V4.1 Flash zero-shot trên 30 CVE + 50 mẫu Python",
              "Mục 4.2"],
             ["Hướng B2 – Validator",
              "ast.parse/nasm + subprocess sandbox; tỷ lệ syntax-valid trên mã sinh",
              "Mục 4.3"],
             ["Demo Streamlit", "6 tab, kiểm thử AppTest 0 exception, smoke test ra mã khớp ground truth",
              "Chương 5"]],
            "Đối chiếu mục tiêu và kết quả đạt được của nhóm.", widths=[3.6, 6.8, 2.2], font_size=10.2)

    R.h2("1.3. Đóng góp của nhóm")
    R.bullets([
        "**Dựng lại mã nguồn còn thiếu của repo gốc:** hàm đọc dữ liệu, ánh xạ feature, seed; viết "
        "`metrics_rq1.py` có tham số hóa (nhận prediction ngoài `post_result`), thêm cột so sánh "
        "“ExploitGen (self)” và ghi rõ nguồn từng cột trong báo cáo sinh ra.",
        "**Tái lập trung thực:** rà soát toàn bộ số liệu RQ1; phát hiện và công bố giới hạn của "
        "metric trên mã dài; phát hiện `code_tokenize` 0.2.1 không tương thích `tree_sitter` 0.26.0 "
        "khiến `clean_code_python` rơi vào nhánh fallback — sửa bằng cách pin `tree-sitter==0.21.3` "
        "kèm grammar `tree-sitter-python v0.21.0` (`setup_tokenizer.py`), đếm rõ số dòng fallback "
        "và sửa số self Python từ 30,01 / 60,53 / 36,27 (tokenizer lỗi) lên 82,06 / 70,69 / 54,67 "
        "theo protocol Paper Table 4.",
        "**Sửa lỗi suy luận trên CPU:** bỏ các chỗ mã hóa cứng `torch.cuda` trong `model.py` để "
        "beam search chạy được trên máy không GPU; nhờ đó có app demo chạy cục bộ.",
        "**Phân tích lỗi định lượng:** script tự động phân loại hơn 136 + 168 mẫu sai thành nhóm "
        "token/thanh ghi/hằng số/định danh và thống kê các cặp (ref → hyp) phổ biến.",
        "**Đóng góp dữ liệu và đánh giá ngoài miền:** bộ 30 PoC CVE 2024–2026 có nguồn rõ ràng "
        "(Exploit-DB + CVE Services API), script thu thập tái lập được, đánh giá domain shift và "
        "zero-shot; benchmark LLM zero-shot đầu tiên cho bài toán này trong phạm vi đồ án.",
        "**Bộ công cụ dùng lại:** validator hai lớp cho Python/Assembly, app Streamlit sáu tab, "
        "toàn bộ lệnh tái lập trong README và Phụ lục A.",
    ])

    R.h2("1.4. Tổ chức báo cáo")
    R.p("Báo cáo gồm sáu chương: Chương 1 giới thiệu bối cảnh, mục tiêu, đóng góp; Chương 2 "
        "trình bày cơ sở lý thuyết về canonicalization, kiến trúc ExploitGen, sáu câu hỏi nghiên "
        "cứu và các độ đo; Chương 3 báo cáo tái hiện RQ1, RQ2 (tự động), RQ3, phân tích lỗi và "
        "các phát hiện kỹ thuật; Chương 4 trình bày bốn phần mở rộng TC4 (Hướng A, B1, B2 và bộ "
        "dữ liệu); Chương "
        "5 mô tả demo Streamlit và hướng dẫn tái lập; Chương 6 kết luận, hạn chế và hướng phát "
        "triển. Phụ lục A liệt kê lệnh tái lập; Phụ lục B mô tả cấu trúc thư mục mã nguồn.")


def chapter2(R: Report):
    R.h1("CHƯƠNG 2. CƠ SỞ LÝ THUYẾT VÀ PHƯƠNG PHÁP")
    R.h2("2.1. Template-based canonicalization và slot map")
    R.p("Ý tưởng cốt lõi của ExploitGen là tách phần “bất biến theo cú pháp” khỏi phần “định "
        "danh cụ thể” trong cặp (mô tả, mã). Một bộ phân tích canonicalization của bài báo "
        "(hiện thực trong `utils/OurCanonical.py`) chuẩn hóa đồng thời mô tả tự nhiên và mã nguồn:")
    R.bullets([
        "**Làm sạch NL:** tách câu, chuẩn hóa dấu nháy, chuẩn hóa mô tả hành vi (stdz_intent), "
        "trích xuất các đoạn chuỗi định danh/literal thành slot.",
        "**Làm sạch mã:** bỏ comment, chuẩn hóa khoảng trắng, tách token (với Python sử dụng "
        "code_tokenize/tree-sitter; với Assembly dùng bộ thay thế chuỗi).",
        "**Canonicalize mã & NL:** thay tên định danh, chuỗi ký tự, hằng số bởi `var0`, `var1`, "
        "… (`temp_code`, `temp_nl`) và lưu bảng ánh xạ `slot_map`. Nhờ đó hai câu khác nhau về "
        "định danh nhưng giống hành vi có cùng dạng template.",
        "**Decanonicalize:** từ mã canonical dự đoán và `slot_map`, khôi phục lại định danh/literal "
        "để thu được `raw_code` (hoặc ở mức intent: `temp_nl` → mô tả chuẩn hóa).",
    ])
    R.p("Ví dụ thực tế từ `data/python/test.csv` (mẫu 0) minh họa cho quá trình này:")
    R.code("raw_nl  : initialize bad_chars to the string '\\x0a\\x00\\x0d'\n"
           "temp_nl : initialize var0 to string var2\n"
           "raw_code : bad_chars = '\\x0a\\x00\\x0d'\n"
           "temp_code: var0 = '\\x0a\\x00\\x0d'")
    R.p("Một ví dụ phức tạp hơn (mẫu 1) cho thấy placeholder không chỉ cho biến:")
    R.code("raw_nl  : remove '\\x' from the second argument, decode it in hexadecimal, and save in bad_chars\n"
           "temp_nl : remove var0 from second argument, decode it in hexadecimal, and save in var1\n"
           "raw_code : bad_chars = sys.argv[2].replace('\\\\x','').decode('hex')\n"
           "temp_code: var1 = sys.argv[2].replace('\\\\x','').decode('hex')")
    R.p("Lợi ích của canonicalization là giảm không gian đầu ra: mô hình không cần “đoán” tên "
        "biến tự do mà chỉ cần sinh chuỗi token `varN` đúng cấu trúc, còn định danh được khôi "
        "phục ở bước sau từ `slot_map`. Giới hạn đi kèm là bước decanonicalize phụ thuộc chất "
        "lượng slot map; nếu placeholder không giữ được số lượng, việc khôi phục có thể rơi vào "
        "trạng thái sai (một số mẫu roundtrip dưới 0,95 ở bộ CVE 2024–2026, xem Chương 4).")

    R.h2("2.2. Kiến trúc mô hình ExploitGen")
    R.p("ExploitGen được xây dựng trên nền CodeBERT-base [2] (mã nguồn mở tại "
        "`microsoft/codebert-base`). Mô hình nhận vào ba trường dữ liệu: mô tả gốc `raw_nl` "
        "(source), mô tả canonical `temp_nl` (similarity) và mã canonical `temp_code` (target). "
        "Kiến trúc gồm các thành phần sau (Hình 2.1 và Hình 2.2):")
    R.figure("paper_fig2_framework.png",
             "Framework of ExploitGen — trích nguyên Fig. 2 từ bài báo gốc [1] (Yang et al., JSS 197, 2023).",
             width_cm=16.4)
    R.p("Hình 2.1 cho thấy toàn bộ quy trình gồm ba phần: **(a) Data Processing** — Template Parse "
        "biến cặp `<NL, CODE>` thành `Temp-Code`, `Raw-NL`, `Temp-NL`; **(b) Model Architecture** — "
        "hai encoder CodeBERT (Raw Encoder và Temp Encoder), Semantic Attention, Fusion, residual "
        "và Transformer Decoder; **(c) Model Application** — khi suy luận, Template Parse sinh "
        "`Raw-NL`, `Temp-NL`, `Slot-map`, mô hình đã huấn luyện sinh `Temp-Code` bằng Beam Search "
        "rồi khôi phục `Raw-Code`. Hình 2.2 mô tả chi tiết mô hình bên trong: hai encoder cùng khởi "
        "tạo từ CodeBERT nhưng không chia sẻ trọng số, semantic attention tổng hợp hidden state của "
        "cả 12 lớp, fusion kết hợp hai biểu diễn và decoder sinh mã từng token.")
    R.figure("paper_fig5_model.png",
             "Kiến trúc mô hình chi tiết — trích nguyên Fig. 5 từ bài báo gốc [1]: Raw/Temp Encoder, "
             "Semantic Attention Layer, Fusion Layer và Transformer Decoder.",
             width_cm=13.6)
    R.bullets([
        "**Hai bộ mã hóa CodeBERT:** một nhánh mã hóa mô tả gốc `raw_nl` (raw encoder), nhánh thứ "
        "hai nhận cặp `(temp_nl, temp_code)` phục vụ cơ chế chú ý ngữ nghĩa; cả hai khởi tạo từ "
        "trọng số pretrained CodeBERT.",
        "**Semantic attention đa lớp** (`layer_attention`): thay vì chỉ dùng biểu diễn lớp cuối, "
        "mô hình trích `hidden_states[1..12]` của bộ mã hóa canonical để tổng hợp thông tin ngữ "
        "nghĩa xuyên các lớp, giúp nối ngữ nghĩa mô tả tự nhiên với cấu trúc mã.",
        "**Fusion** (`fusion`): kết hợp biểu diễn raw và biểu diễn sau attention theo các phép "
        "concat / diff / product (và một nhánh single khi tắt fusion); trong cấu hình mặc định "
        "dùng concat.",
        "**Residual connection:** cộng biểu diễn encoder thô vào biểu diễn đã hợp nhất "
        "(`encoder_output = raw_source_outputs + encoder_output`) trước khi đưa sang decoder, "
        "nhằm bảo toàn thông tin từ mô tả gốc.",
        "**Decoder & beam search:** decoder seq2seq (cross-attention) sinh `temp_code` từng "
        "token, tối ưu cross-entropy; khi suy luận dùng beam search với kích thước chùm `k` "
        "(mặc định 10 trong đánh giá bài báo, 2 trong demo/app để tiết kiệm thời gian CPU).",
    ])
    R.p("Các công tắc ablation trong mã nguồn gốc gồm `layer_attention`, `fusion`, `l2_norm`; "
        "hàm residual hiện được viết trực tiếp trong `model.py` nên không thể bật/tắt bằng cờ. "
        "Nhóm giữ nguyên kiến trúc khi tái hiện RQ1 (mặc định bật cả ba) và ghi nhận đây là "
        "điểm cần sửa nếu muốn làm ablation RQ5 (xem Mục 3.8).")

    R.h2("2.3. Sáu câu hỏi nghiên cứu của bài báo")
    R.p("Bài báo ExploitGen đặt ra sáu câu hỏi nghiên cứu RQ1–RQ6, được tóm tắt trong Bảng 2.1. "
        "Đồ án tái hiện đầy đủ RQ1, hoàn thành RQ2 ở mức kiểm tra cú pháp tự động (không human "
        "review) và RQ3 ở mức phân tích mô tả in-domain; RQ4–RQ6 và phần ngữ nghĩa của RQ2 chưa "
        "nằm trong phạm vi thực nghiệm (xem Mục 3.8).")
    R.table(["Câu hỏi", "Nội dung", "Cách đánh giá của bài báo", "Trạng thái đồ án"],
            [["RQ1", "ExploitGen có hiệu quả so với các mô hình sinh mã hiện có trong sinh mã khai "
                     "thác không?", "So sánh BLEU-4, ROUGE-W, EM với 6 baseline trên Assembly và "
                     "Python; kiểm định Wilcoxon (Table 6)", "Đã tái hiện (Chương 3)"],
             ["RQ2", "ExploitGen đúng cú pháp và ngữ nghĩa ở mức nào?",
              "Phân tích tĩnh cho cú pháp + human evaluation cho ngữ nghĩa (Fig. 9)",
              "Đã làm phần tự động (Mục 3.6): syntax-valid; không human review/ngữ nghĩa"],
             ["RQ3", "Độ dài mô tả (NL) và mã ảnh hưởng thế nào?",
              "Phân tích ROUGE-W theo các khoảng độ dài NL/mã (Fig. 10)",
              "Đã thực hiện (Mục 3.7): ROUGE-W theo độ dài; mẫu dài ít, mô tả"],
             ["RQ4", "Định dạng đầu vào (raw/template) ảnh hưởng thế nào?",
              "Ablation 4 định dạng Raw→Raw, Raw→Temp, Temp→Temp, Dual→Temp (Table 7)",
              "Chưa tái hiện (xem 3.8)"],
             ["RQ5", "Semantic Attention và Fusion đóng góp bao nhiêu?",
              "Ablation 4 tổ hợp SEM/FUS (Table 8)", "Chưa tái hiện (xem 3.8)"],
             ["RQ6", "Adaptive Pretraining và Two-Stage Training đóng góp gì?",
              "Ablation 4 tổ hợp APT/TST (Table 9)",
              "Chưa tái hiện; self dùng `codebert-base` không APT/TST (Chương 3)"]],
            "Tóm tắt sáu câu hỏi nghiên cứu của ExploitGen [1] và trạng thái tái hiện.",
            widths=[1.3, 3.7, 4.7, 3.5], font_size=9.4)

    R.h2("2.4. Độ đo đánh giá và kiểm định thống kê")
    R.p("**BLEU-4** [3]: so khớp trùng n-gram 1–4 giữa mã dự đoán và mã tham chiếu, có phạt độ "
        "dài (brevity penalty). Đồ án cài đặt theo protocol tái lập được của Paper Table 4: "
        "trung bình cộng `nltk.sentence_bleu` trên từng câu, truyền trực tiếp chuỗi ký tự "
        "(character-level), trọng số đều cho 1–4-gram, smoothing `SmoothingFunction().method1`. "
        "Protocol này cho số liệu khớp Paper Table 4 ở hầu hết các dòng.")
    R.p("**ROUGE-W** [4]: đo chuỗi con chung dài nhất có trọng số (weighted LCS), phản ánh thứ "
        "tự token và khoảng cách giữa các token khớp. Đồ án dùng thư viện `easy-rouge` "
        "(`rouge_w`), lấy về dạng phần trăm.")
    R.p("**Exact Match (EM):** phần trăm mẫu có mã sinh ra bằng hoàn toàn mã tham chiếu sau khi "
        "chuẩn hóa whitespace (theo `metrics_rq1.py`). Nếu chuỗi khác dù chỉ một ký tự, mẫu tính "
        "là sai. Trong Chương 3, nhóm bổ sung **EM token** (so khớp token sau khi bỏ khác biệt "
        "khoảng trắng) để tách ảnh hưởng của tokenizer khỏi năng lực nội dung.")
    R.p("**Syntax-valid:** tỷ lệ mã sinh ra phân tích được cú pháp (`ast.parse` cho Python; "
        "`nasm -f bin` cho Assembly trong validator, xem Mục 4.3). Đây là tín hiệu bổ trợ vì "
        "các metric bề mặt không đo được tính thực thi của mã.")
    R.p("**Kiểm định Wilcoxon:** bài báo dùng kiểm định dấu hạng Wilcoxon paired trong RQ1 "
        "(Table 6) để so sánh ExploitGen với ba baseline CodeGPT-Adapted, CodeBERT, Transformer "
        "trên cả ba độ đo. `Wilcoxon.py` gốc chỉ tính ROUGE-W/EM cho hai baseline nên nhóm viết "
        "`wilcoxon_rq1.py` (dùng `scipy.stats.wilcoxon`, hai phía, hiệu chỉnh Holm–Bonferroni) "
        "để chạy đủ 18 test chính khớp Table 6 và 18 test bổ sung cho mô hình tự huấn luyện, dùng "
        "cùng `post_result` + reference `test.csv` và protocol BLEU của Paper Table 4. Kết quả chi "
        "tiết ở Mục 3.3: p-value cả ba độ đo khớp Table 6 ở mức làm tròn (trừ lệch nhỏ ở "
        "Assembly–Transformer do ties/phiên bản scipy); 17/18 test chính đạt p < 0,05 sau Holm "
        "(ngoại lệ duy nhất là Assembly–CodeGPT_Adapted–EM, p = 0,0527 so với paper 0,05). Với "
        "self, sau Holm chỉ khác biệt có ý nghĩa so với Transformer ở cả ba độ đo và hai ngôn ngữ, "
        "thêm Python–CodeBERT BLEU-4 (self thấp hơn).")

    R.h2("2.5. Các nghiên cứu liên quan")
    R.bullets([
        "**CodeBERT** [2]: mô hình transformer hai chiều tiền huấn luyện trên cặp ngôn ngữ – mã "
        "(CodeSearchNet), nền tảng cho hầu hết mô hình sinh mã hiện đại.",
        "**CodeGPT / CodeXGLUE** [5]: CodeGPT là mô hình sinh mã theo kiến trúc GPT huấn luyện "
        "trên mã; CodeXGLUE cung cấp bộ benchmark cho nhiều bài toán mã, trong đó có sinh mã từ NL.",
        "**Các baseline trong bài báo:** Seq2Seq, Transformer (attention cơ bản), CodeBERT "
        "(encoder-decoder), CodeGPT, CodeGPT_Adapted, DualSC và ExploitGen. Nhóm dùng lại "
        "`post_result/` của tác giả cho các baseline để bảo đảm đúng điều kiện so sánh.",
        "**LLM sinh mã hiện đại:** các mô hình ngôn ngữ lớn (như DeepSeek V4.1 Flash được dùng ở "
        "Hướng B1) có thể sinh đoạn mã dài hơn nhiều giới hạn 64 token của ExploitGen, đặt ra câu "
        "hỏi về vị trí của mô hình chuyên biệt nhỏ gọn so với LLM zero-shot.",
        "**Sinh mã khai thác tự động:** ngoài ExploitGen, hướng nghiên cứu này gắn với các bộ dữ "
        "liệu Exploit-DB, Metasploit, và các CVE advisory; thách thức lớn nhất là đánh giá đúng "
        "chất lượng mã khai thác (cần thực thi hoặc chuyên gia) bên cạnh metric trùng khớp.",
    ])

    R.h2("2.6. Phân tích ưu và nhược điểm của phương pháp ExploitGen")
    R.p("Để đánh giá phương pháp một cách khách quan, Bảng 2.2 tổng hợp ưu điểm và nhược điểm "
        "của ExploitGen theo từng khía cạnh, đối chiếu với kết quả thực nghiệm ở Chương 3–4.")
    R.table(["Khía cạnh", "Ưu điểm", "Nhược điểm / rủi ro"],
            [["Canonicalization & slot map",
              "Thu hẹp không gian sinh mã: mô hình chỉ cần sinh `varN` đúng cấu trúc, giảm phụ "
              "thuộc tên biến; `slot_map` khôi phục literal/định danh ở bước sau.",
              "Phụ thuộc chất lượng canonicalize/decanonicalize; placeholder dư hoặc `slot_map` "
              "lệch làm mã sau khôi phục sai (một số mẫu CVE có roundtrip < 0,95)."],
             ["Kiến trúc hai encoder + semantic attention + fusion + residual",
              "Khai thác cả mô tả gốc `raw_nl` và cặp template `(temp_nl, temp_code)`; attention "
              "đa lớp giữ ngữ nghĩa; residual bảo toàn thông tin từ mô tả gốc.",
              "Nhiều thành phần nên tốn bộ nhớ/thời gian huấn luyện; residual bị hard-code nên "
              "khó bật/tắt để mở rộng ablation; hai encoder CodeBERT làm mô hình nặng hơn."],
             ["Dữ liệu & miền áp dụng",
              "Phù hợp với snippet ngắn có cấu trúc lặp trong tập in-domain; vượt phần lớn baseline "
              "trên Assembly/Python ở BLEU-4/ROUGE-W (Chương 3).",
              "Giới hạn 64 token và học trên snippet ngắn; không tổng quát hóa sang PoC CVE dài "
              "(EM = 0, syntax-valid 40% trên bộ CVE 2024–2026 mới)."],
             ["Đánh giá",
              "Bộ độ đo BLEU-4/ROUGE-W/EM quen thuộc, dễ tái lập; protocol BLEU của bài báo và "
              "kiểm định Wilcoxon đã được tái lập khớp Paper Table 4/Table 6.",
              "Metric bề mặt không đo tính thực thi/an toàn; BLEU phụ thuộc implementation; "
              "RQ2 mới dừng ở kiểm tra cú pháp, chưa đánh giá ngữ nghĩa; EM rất nhạy với một literal sai."],
             ["Hiệu quả thực tiễn",
              "Mô hình nhỏ gọn, sau khi sửa hard-code CUDA có thể chạy CPU và tích hợp vào demo, "
              "validator như hệ sinh thái công cụ.",
              "So với LLM zero-shot hiện đại, mô hình kém linh hoạt và bị giới hạn độ dài; phù "
              "hợp nhất trong pipeline hybrid (LLM + template + validator)."]],
            "Phân tích ưu và nhược điểm của phương pháp ExploitGen (tổng hợp từ Chương 3–4).",
            widths=[2.7, 6.0, 5.9], font_size=9.2, header_size=9.5)
    R.p("Tóm lại, ExploitGen có giá trị ở việc đưa tri thức cấu trúc vào quá trình sinh mã qua "
        "template canonicalization và cơ chế attention/fusion, đổi lại là phụ thuộc slot map, "
        "giới hạn độ dài và chi phí huấn luyện. Các hạn chế này chính là cơ sở cho những hướng "
        "mở rộng ở Chương 4 (dữ liệu CVE dài, LLM zero-shot, validator).")
