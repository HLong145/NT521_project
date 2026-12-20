# -*- coding: utf-8 -*-
"""Phần 4 báo cáo: Chương 5 (demo), Chương 6 (kết luận), tài liệu tham khảo, phụ lục."""


def chapter5(R):
    R.h1("CHƯƠNG 5. HỆ THỐNG DEMO STREAMLIT VÀ HƯỚNG DẪN TÁI LẬP")
    R.h2("5.1. Kiến trúc ứng dụng và sáu tab chức năng")
    R.p("Ứng dụng `app.py` được viết bằng Streamlit 1.65, chạy cục bộ trên CPU mà không cần GPU. "
        "Ứng dụng có thể gọi thẳng các mô-đun của đồ án (OurCanonical, mô hình ExploitGen đã sửa "
        "lỗi CUDA, validator, dữ liệu CVE mới và JSON kết quả benchmark) nên vừa là công cụ minh "
        "họa, vừa là giao diện kiểm chứng toàn bộ kết quả trong báo cáo.")
    R.table(["Tab", "Chức năng chính", "Nguồn dữ liệu / mô-đun"],
            [["Sinh mã", "Chọn ngôn ngữ (Assembly/Python), nhập mô tả NL hoặc chọn mẫu, chọn "
                            "beam size; hiển thị `temp_nl`, slot map, `temp_code` rồi `raw_code` "
                            "sau decanonicalize, kèm trạng thái validator.", "`app.generate()` → `model.predict()`"],
             ["Slot Map / Canonical", "Trực quan hóa quá trình canonicalize/decanonicalize thật "
                                         "bằng OurCanonical: mô tả gốc → chuẩn hóa, mã gốc → mã template, "
                                         "slot map; không dùng mô phỏng regex.", "`utils/OurCanonical.py`"],
             ["Kết quả RQ1 & Phân tích lỗi", "Bảng điểm 8 mô hình × 3 metric cho Assembly/Python; "
                                              "bảng nhóm lỗi, top cặp thay thế và ví dụ đúng/sai.", "`result/RQ1_metrics.csv`, `result/error_analysis.md`"],
             ["Validator (cú pháp + sandbox)", "Dán mã hoặc chọn mẫu; chạy `ast.parse`/`nasm`, "
                                                "tuỳ chọn thực thi sandbox với timeout; hiển thị JSON kết quả.", "`validator.py`"],
             ["CVE mới 2024–2026 (TC4)", "Bảng domain shift và metric zero-shot; chọn một CVE để "
                                            "xem metadata, mô tả CVE, PoC gốc; sinh mã zero-shot và kiểm tra cú pháp.", "`data/cve_new/*`, `result/cve_new_analysis.json`"],
             ["LLM Benchmark (Hướng B1)", "Hai bảng so sánh DeepSeek V4.1 Flash với ExploitGen "
                                             "trên CVE và Python-50; nhận xét trung thực và file Markdown đầy đủ.", "`result/llm_bench/*`"]],
            "Sáu tab chức năng của ứng dụng demo Streamlit.", widths=[3.1, 7.8, 4.4], font_size=9.6)
    R.h2("5.2. Luồng xử lý sinh mã và các điểm kỹ thuật")
    R.p("Hàm `generate(lang, nl, beam_size)` thực hiện bốn bước: (1) `load_model(lang)` nằm trong "
        "`st.cache_resource` nên mỗi ngôn ngữ chỉ nạp một lần; (2) canonicalize mô tả đầu vào "
        "bằng OurCanonical (`clean_nl`, `stdz_intent`) để có `temp_nl` và `slot_map` — nếu bước "
        "này lỗi (ví dụ thiếu NLTK wordnet/omw-1.4), giao diện hiển thị cảnh báo rõ thay vì "
        "fallback âm thầm; (3) gọi `model.predict(raw_nl, temp_nl)` với beam search (mặc định "
        "2–3 trong demo) trả về chuỗi `temp_code`; (4) gọi decanonicalize để có mã nguồn thường, "
        "đồng thời chạy validator. "
        "Checkpoint được nạp từ `runs/<lang>/checkpoint-best-rouge/pytorch_model.bin`; cấu hình "
        "và tokenizer lấy từ `models/codebert-base`. Trên CPU, sinh một mẫu với beam 2 mất "
        "khoảng vài giây.")
    R.p("Để chuẩn bị dữ liệu cho `stdz_intent` (OurCanonical dùng WordNet), cần tải gói NLTK "
        "`wordnet` và `omw-1.4`; khi chạy sau proxy cần bật biến môi trường "
        "`NLTK_ALLOW_PROXIED_URLOPEN=1` như hướng dẫn trong README.")
    R.code("$env:NLTK_ALLOW_PROXIED_URLOPEN = \"1\"\n"
           "..\\.venv\\Scripts\\python.exe -m nltk.downloader wordnet omw-1.4\n"
           "cd ExploitGen\n"
           "..\\.venv\\Scripts\\streamlit.exe run app.py\n"
           "# Kiểm thử không cần giao diện:\n"
           "..\\.venv\\Scripts\\python.exe app.py --smoke assembly 0 --beam_size 2\n"
           "..\\.venv\\Scripts\\python.exe app.py --smoke python 0 --beam_size 2")
    R.h2("5.3. Kết quả kiểm thử demo")
    R.table(["Hạng mục kiểm thử", "Kết quả"],
            [["AppTest (Streamlit) toàn bộ ứng dụng", "6 tab · 5 dataframe · **0 exception**"],
             ["Smoke test Assembly mẫu 0", "Mã sinh ra chứa `_start :` (khớp cấu trúc nhãn ground truth)"],
             ["Smoke test Python mẫu 0", "Mã sinh ra `bad_chars = '\\x0a\\x00\\x0d'` khớp đúng ground truth"],
             ["Tab CVE chọn CVE-2026-59726", "Hiển thị metadata + zero-shot sinh mã, validator báo cảnh báo cú pháp (kết quả 40% syntax-valid toàn bộ 30 mẫu)"],
             ["Kiểm tra kiểu dữ liệu bảng", "Đã sửa cảnh báo Arrow mixed-type (cột ký tự chuyển sang chuỗi)"]],
            "Kết quả kiểm thử tự động và smoke test ứng dụng demo.", widths=[4.6, 9.8], font_size=10)
    R.p("Toàn bộ lệnh tái lập RQ1, phân tích lỗi, thu thập CVE, benchmark LLM và validator được "
        "liệt kê ở Phụ lục A. Kho mã còn có `README.md` mô tả từng chức năng cùng lưu ý rủi ro "
        "trình bày số liệu: ứng dụng chỉ hiển thị kết quả có tệp nguồn trong `result/`; kết quả "
        "kiểm định Wilcoxon đã chạy lại nằm ở `result/wilcoxon_rq1.*`.")


def chapter6(R):
    R.h1("CHƯƠNG 6. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
    R.h2("6.1. Kết quả đạt được")
    R.p("Đồ án đã hoàn thành mục tiêu tái hiện có kiểm chứng thực nghiệm RQ1 của ExploitGen, "
        "bổ sung RQ2 ở mức kiểm tra cú pháp tự động và RQ3 ở mức phân tích mô tả in-domain, "
        "đồng thời xây dựng được bộ công cụ mở rộng bao gồm dữ liệu, đánh giá, validator và demo:")
    R.bullets([
        "**Tái hiện RQ1:** checkpoint tự huấn luyện trên Google Colab cho hai ngôn ngữ; kết quả "
        "Assembly 84,01 / 70,54 / 55,08% (BLEU-4 / ROUGE-W / EM) và Python 82,06 / 70,69 / "
        "54,67% (N = 305 và 375). Trên Assembly, mô hình xếp thứ hai ở BLEU-4/ROUGE-W nhưng thứ "
        "ba ở EM (sau ExploitGen gốc 66,89% và CodeGPT_Adapted 61,31%). Trên Python, mô hình xếp "
        "thứ tư ở cả ba độ đo, thấp hơn ExploitGen của bài báo (91,27 / 75,68 / 70,93) và các "
        "baseline CodeBERT/CodeGPT_Adapted. Mức thấp hơn paper có thể liên quan tới việc nhóm dùng "
        "`microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT, không có two-stage "
        "training, và dùng lr 5×10⁻⁵ / batch 16 thay vì 4×10⁻⁵ / batch 32 (các khác biệt này chưa "
        "được ablation riêng từng yếu tố).",
        "**Minh bạch tái lập:** `metrics_rq1.py` chạy lại tái lập đúng các tệp kết quả đã lưu; "
        "baseline được tính lại từ `post_result` với reference `test.csv` cột `raw_code` theo "
        "đúng protocol Paper Table 4 (cả BLEU-4, ROUGE-W, EM khớp Table 4 ở mức làm tròn, riêng "
        "dòng CodeGPT lệch nhỏ); kiểm định Wilcoxon paired cũng được chạy lại bằng "
        "`wilcoxon_rq1.py` (18 test chính + 18 test self, hiệu chỉnh Holm) và khớp Paper Table 6 "
        "ở cả ba độ đo (`result/wilcoxon_rq1.*`); cột (self) có ghi nguồn và dùng `--clean_pred`.",
        "**Kiểm định Wilcoxon RQ1:** `wilcoxon_rq1.py` chạy đủ 18 test chính (ExploitGen vs 3 "
        "baseline × 3 độ đo × 2 ngôn ngữ) theo Table 6 và 18 test bổ sung cho self; 17/18 test "
        "chính đạt p < 0,05 sau hiệu chỉnh Holm (ngoại lệ Assembly–CodeGPT_Adapted–EM p = 0,0527, "
        "paper ghi 0,05); p-value cả ba độ đo khớp Table 6 ở mức làm tròn (lệch nhỏ ở "
        "Assembly–Transformer do ties/scipy); với self, sau Holm chỉ khác biệt có ý nghĩa so với "
        "Transformer (cả ba độ đo, hai ngôn ngữ) và Python–CodeBERT BLEU-4 (self thấp hơn).",
        "**RQ2 (phần tự động) — độ đúng cú pháp:** `rq2_syntax.py` kiểm tra toàn bộ prediction "
        "của 6 baseline + ExploitGen + ExploitGen (self) + mã tham chiếu trên hai ngôn ngữ. "
        "ExploitGen self đạt 93,87% Python và 92,79% Assembly (fragment-tolerant; strict "
        "76,80%/69,84%), mã tham chiếu đạt 99,47%/98,69%. Không có human review và không đánh "
        "giá ngữ nghĩa; kết quả cho thấy syntax-valid là metric yếu, không thay thế BLEU/ROUGE/EM.",
        "**RQ3 — ảnh hưởng của độ dài NL/mã:** `rq3_length.py` tính ROUGE-W theo bucket 10 token "
        "và hệ số Spearman trên test in-domain. Tương quan giữa độ dài và ROUGE-W đều âm "
        "(ExploitGen từ −0,439 đến −0,683), nhất quán xu hướng bài báo; nhóm ngắn có ROUGE-W cao "
        "hơn rõ rệt. Do test set lệch mẫu ngắn (Python NL>40 chỉ 2 mẫu, code>40 chỉ 1; Assembly "
        "NL>35 là 0, code>50 là 16), kết quả chỉ mang tính mô tả, không kiểm định mạnh.",
        "**Phân tích lỗi:** định lượng 136 mẫu sai Assembly và 168 mẫu sai Python thành các nhóm "
        "hành vi; chỉ ra điểm yếu chính (token cấu trúc với Assembly; literal và định danh với "
        "Python).",
        "**Khắc phục lỗi kỹ thuật:** sửa hard-code CUDA để suy luận CPU; sửa thứ tự tham số "
        "`evaluate_list` trong `model.py`; pin `tree-sitter==0.21.3` + grammar "
        "`tree-sitter-python v0.21.0` để tokenizer Python chạy thật, đếm `TokenizeFail` và sửa "
        "số self Python từ 30,01 / 60,53 / 36,27 lên 82,06 / 70,69 / 54,67.",
        "**Bốn sản phẩm TC4:** bộ 30 CVE 2024–2026 (25/30 mới 2025–2026) + đánh giá OOD; "
        "benchmark LLM DeepSeek V4.1 Flash (Python-50 DeepSeek vượt ở cả bốn chỉ số; CVE BLEU-4 "
        "6,64, syntax-valid 100% nhưng EM 0%); validator hai lớp; ứng dụng Streamlit 6 tab.",
        "**Tính trung thực:** các hạn chế và phần chưa làm (RQ4–RQ6 và phần ngữ nghĩa của RQ2) "
        "được nêu rõ, không suy diễn quá mức từ metric bề mặt; demo không hiển thị số liệu chưa "
        "kiểm chứng.",
    ])
    R.h2("6.2. Hạn chế của đồ án")
    R.bullets([
        "**RQ4–RQ6 và phần ngữ nghĩa của RQ2 chưa tái hiện:** RQ2 mới dừng ở kiểm tra cú pháp tự "
        "động trên snippet (không human review, không đánh giá ngữ nghĩa và không đánh giá ở mức "
        "chương trình hoàn chỉnh); RQ3 mới phân tích mô tả in-domain vì các nhóm dài có rất ít "
        "mẫu (Python NL>40: 2, code>40: 1; Assembly NL>35: 0, code>50: 16); script chưa có cờ "
        "cho định dạng đầu vào (RQ4) và cố định cờ kiến trúc, residual hard-code (RQ5); chưa có "
        "FG-CodeBERT/APT/TST (RQ6). Ngân sách GPU ước tính ≥16–26 giờ cho riêng RQ4–RQ5, chưa kể "
        "pretraining. Các câu hỏi về vai trò của template augmentation, attention/fusion và chiến "
        "lược tiền huấn luyện vì vậy vẫn để ngỏ trong báo cáo này.",
        "**Chưa huấn luyện lại 6 mô hình baseline:** các cột baseline là số liệu `post_result` "
        "của bài báo; môi trường Colab khác với tác giả gốc nên so sánh chéo cột (self) với "
        "baseline mang tính tham khảo có kiểm soát.",
        "**Thiếu log huấn luyện:** không có đường cong loss/ppl theo epoch trong kho mã; báo cáo "
        "không thể phân tích động học hội tụ hay early-stop.",
        "**Giới hạn của độ đo tự động:** BLEU/ROUGE/EM không đo tính thực thi; mã dài (CVE) cho "
        "giá trị ~0 ở cả mô hình tốt lẫn kém; RQ2 mới kiểm tra cú pháp, chưa đánh giá ngữ nghĩa "
        "hay mức chương trình hoàn chỉnh. LLM benchmark còn nhỏ (1 LLM, 80 mẫu, nguy cơ "
        "contamination pretraining).",
        "**Validator dừng ở mức cú pháp:** chưa xác nhận Docker runtime; đầu ra Assembly là "
        "fragment nên tỷ lệ NASM thấp phản ánh cả hạn chế dữ liệu lẫn mô hình (strict/raw "
        "76,8% Python và 56,07% Assembly; checker fragment-tolerant của RQ2 cho 93,87%/92,79%); "
        "sandbox chưa được kiểm định an toàn chuyên sâu (chỉ tắt mạng, giới hạn tài nguyên cơ bản).",
        "**Kiểm định thống kê:** 17/18 test chính đạt p < 0,05 sau Holm; ô "
        "Assembly–CodeGPT_Adapted–EM có p = 0,0527 không đạt (paper ghi 0,05). p-value cả ba độ "
        "đo khớp Table 6 ở mức làm tròn (lệch nhỏ ở Assembly–Transformer do ties/scipy); với "
        "ExploitGen self, sau Holm chỉ khác biệt có ý nghĩa so với Transformer ở cả ba độ đo và "
        "hai ngôn ngữ, thêm Python–CodeBERT BLEU-4 (self thấp hơn: 82,06 so với 87,93; p Holm = "
        "0,040), nên chưa đủ để khẳng định self hơn CodeBERT/CodeGPT_Adapted.",
        "**Kích thước dữ liệu mở rộng nhỏ:** 30 CVE và 50 mẫu Python con; chưa gồm PoC nhiều "
        "tệp, nhiều ngôn ngữ hay CVE chưa có PoC công khai.",
        "**Khác biệt huấn luyện so với bài báo:** nhóm dùng `microsoft/codebert-base` thay vì "
        "FG-CodeBERT, không có DAPT/TAPT, không có two-stage training, và dùng lr 5×10⁻⁵ / batch "
        "16 thay vì 4×10⁻⁵ / batch 32. Đây là những khác biệt có thể góp phần giải thích việc self "
        "thấp hơn ExploitGen gốc trên cả ba độ đo ở Python (đặc biệt EM) và BLEU-4/ROUGE-W/EM ở "
        "Assembly; báo cáo không khẳng định nhân quả vì chưa chạy ablation riêng từng yếu tố.",
        "**Tokenizer Python:** đã pin `tree-sitter==0.21.3` + `code_tokenize==0.2.1` + grammar "
        "`tree-sitter-python v0.21.0`; còn 22/375 snippet không parse được nên giữ nguyên chuỗi "
        "gốc (`TokenizeFail`), khiến EM pipeline 54,67% thấp hơn EM token 55,20% đúng 2 mẫu.",
        "**Sai lệch nhỏ ở một số ô tham chiếu:** dòng CodeGPT lệch BLEU-4 so với Paper Table 4 "
        "(77,02 so với 72,05 ở Assembly; 79,99 so với 79,36 ở Python) và p-value Wilcoxon của "
        "Assembly Transformer lệch nhẹ do khác biệt xử lý ties/phiên bản scipy, dù cùng mức ý "
        "nghĩa thống kê.",
    ])
    R.h2("6.3. Hướng phát triển")
    R.bullets([
        "**Hoàn thiện RQ4–RQ6, mở rộng RQ2–RQ3:** bổ sung cờ `--input_format`, `--no_attention`, "
        "`--no_fusion`, `--no_l2_norm` vào `model.py`/`train_exploitgen.py`; chạy ablation "
        "RQ4/RQ5, tiền huấn luyện thích ứng + hai giai đoạn (RQ6); mở rộng RQ3 với nhiều mẫu dài "
        "hơn hoặc phân tích thêm domain shift; mở rộng RQ2 từ cú pháp sang đánh giá ngữ "
        "nghĩa/thực thi tự động trong sandbox (không cần human review); mở rộng kiểm định "
        "Wilcoxon cho các biến thể ablation và hiệu chỉnh đa so sánh; trả lời trọn vẹn câu hỏi "
        "về đóng góp của template, attention/fusion và chiến lược huấn luyện.",
        "**Kiến trúc hybrid LLM – template – validator:** dùng LLM sinh mã dài, chuẩn hóa/ghép "
        "template cho phần cấu trúc, rồi validator hai lớp lọc; có thể thêm cơ chế truy hồi "
        "(RAG) mẫu tương tự từ Exploit-DB.",
        "**Mở rộng ngữ cảnh mô hình:** tăng `max_source/target_length` (ví dụ 256–512) kèm cắt "
        "đoạn/sliding window; huấn luyện trên dữ liệu PoC dài của bộ CVE mới để giảm domain shift.",
        "**Nâng chuẩn đánh giá:** bổ sung CodeBLEU, pass@k thực thi trong sandbox, và rubric "
        "ngữ nghĩa có thể kiểm chứng tự động (ví dụ đối chiếu hành vi với PoC tham chiếu); so "
        "sánh nhiều LLM (trọng số mở và API) với thiết kế few-shot/template prompting công bằng.",
        "**Hoàn thiện sandbox:** kiểm chứng Docker daemon, bổ sung seccomp/no-network/memory-cap "
        "thực tế; cung cấp báo cáo rủi ro khi sinh PoC; giới hạn demo công khai bằng rate-limit.",
        "**Mở rộng dữ liệu:** tự động theo dõi Exploit-DB/CVE hằng tuần, mở rộng sang nhiều "
        "ngôn ngữ (Python, PHP, TypeScript, C), gán nhãn chất lượng PoC, chia tách train/test "
        "theo thời gian để tránh rò rỉ.",
    ])
    R.p("Tóm lại, đồ án đạt được phần cốt lõi của tái hiện khoa học (RQ1 có kiểm chứng, không "
        "tô hồng số liệu) và mở rộng có trách nhiệm (dữ liệu mới, benchmark LLM, validator, "
        "demo). Các câu hỏi nghiên cứu còn lại (RQ4–RQ6 và phần ngữ nghĩa của RQ2) cùng với việc "
        "nâng chuẩn đánh giá và kiến trúc hybrid là những bước phát triển tiếp theo có tính khả "
        "thi và giá trị.")


def references(R):
    R.h1("TÀI LIỆU THAM KHẢO")
    refs = [
        "G. Yang, Y. Zhou, X. Chen, X. Zhang, T. Han, T. Chen. “ExploitGen: Template-augmented "
        "exploit code generation based on CodeBERT.” Journal of Systems and Software, vol. 197, "
        "111577, 2023. DOI: 10.1016/j.jss.2022.111577.",
        "Z. Feng, D. Guo, D. Tang, N. Duan, X. Feng, M. Gong, L. Shou, B. Qin, T. Liu, D. Jiang, "
        "M. Zhou. “CodeBERT: A Pre-Trained Model for Programming and Natural Languages.” Findings "
        "of EMNLP 2020, pp. 1536–1547.",
        "K. Papineni, S. Roukos, T. Ward, W.-J. Zhu. “BLEU: a Method for Automatic Evaluation of "
        "Machine Translation.” Proceedings of ACL 2002, pp. 311–318.",
        "C.-Y. Lin. “ROUGE: A Package for Automatic Evaluation of Summaries.” Workshop on Text "
        "Summarization Branches Out (ACL 2004), pp. 74–81.",
        "S. Lu, D. Guo, S. Ren, J. Huang, A. Svyatkovskiy, A. Blanco, C. Clement, D. Drain, "
        "D. Jiang, D. Tang, et al. “CodeXGLUE: A Machine Learning Benchmark Dataset for "
        "Code Understanding and Generation.” NeurIPS Datasets and Benchmarks 2021.",
        "A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, Ł. Kaiser, "
        "I. Polosukhin. “Attention Is All You Need.” NeurIPS 2017.",
        "Exploit-DB. Online database of public exploits and vulnerable software. "
        "https://www.exploit-db.com (truy cập tháng 12/2026).",
        "CVE Program / CVE Services API. https://cveawg.mitre.org (truy vấn mô tả CVE, tháng 12/2026).",
        "NTDXYG. ExploitGen — mã nguồn gốc và kết quả bài báo. GitHub repository. "
        "https://github.com/NTDXYG/ExploitGen.",
        "Hugging Face. microsoft/codebert-base — pretrained model card and tokenizer.",
        "Streamlit Inc. Streamlit Documentation (phiên bản 1.65). https://docs.streamlit.io.",
        "Python Software Foundation. ast — Abstract Syntax Trees (Python 3.10 Documentation).",
        "DeepSeek / OpenCode. DeepSeek V4.1 Flash (mô hình ngôn ngữ dùng cho benchmark Hướng B1, "
        "truy cập qua OpenCode subagent).",
        "NLTK Project. natural language toolkit — wordnet & omw-1.4 corpora.",
    ]
    for i, ref in enumerate(refs, 1):
        p = R.doc.add_paragraph()
        p.paragraph_format.left_indent = __import__("docx").shared.Cm(0.8)
        p.paragraph_format.first_line_indent = __import__("docx").shared.Cm(-0.8)
        p.paragraph_format.space_after = __import__("docx").shared.Pt(4)
        p.paragraph_format.line_spacing = 1.25
        p.alignment = __import__("docx").enum.text.WD_ALIGN_PARAGRAPH.JUSTIFY
        from report_lib import add_rich
        add_rich(p, f"[{i}] {ref}", size=11.8)


def appendices(R):
    R.h1("PHỤ LỤC A. LỆNH TÁI LẬP")
    R.p("Tất cả lệnh dưới đây chạy từ thư mục gốc của đồ án (hoặc `ExploitGen/` đối với phần "
        "chạy mô hình), dùng Python trong `.venv`. Các lệnh đã được nhóm chạy thực tế khi tạo "
        "số liệu trong báo cáo.")
    R.code("# 1. Tạo môi trường + chuẩn bị tokenizer Python\n"
           "python -m venv .venv\n"
           ".venv\\Scripts\\python.exe -m pip install -r requirements.lock.txt\n\n"
           "# 2. RQ1: tính lại 6 baseline + ExploitGen của bài báo, thêm cột ExploitGen (self)\n"
           "cd ExploitGen\n"
           "..\\.venv\\Scripts\\python.exe setup_tokenizer.py\n"
           "..\\.venv\\Scripts\\python.exe metrics_rq1.py\n"
           "..\\.venv\\Scripts\\python.exe metrics_rq1.py --pred_dir \"runs/{lang}/test_output\" ^\n"
           "   --pred_file test_hyp_decanon.csv --clean_pred --label \"ExploitGen (self)\" --merge\n"
           "# Tái lập decanonicalize batch từ test_hyp.csv (cần đủ spaCy/NLTK/astor/words2num)\n"
           "..\\.venv\\Scripts\\python.exe decanonicalize_batch.py\n\n"
           "# 2a. RQ2 (kiểm tra cú pháp tự động, không human review) + RQ3 (độ dài NL/mã)\n"
           "..\\.venv\\Scripts\\python.exe rq2_syntax.py\n"
           "..\\.venv\\Scripts\\python.exe rq3_length.py\n\n"
           "# 2b. Wilcoxon RQ1 (18 test chính + 18 test self, hiệu chỉnh Holm)\n"
           "..\\.venv\\Scripts\\python.exe wilcoxon_rq1.py\n\n"
           "# 3. Phân tích lỗi\n"
           "..\\.venv\\Scripts\\python.exe error_analysis.py\n\n"
           "# 4. Demo Streamlit + smoke test + validator\n"
           "..\\.venv\\Scripts\\python.exe app.py --smoke assembly 0 --beam_size 2\n"
           "..\\.venv\\Scripts\\python.exe app.py --smoke python 0 --beam_size 2\n"
           "..\\.venv\\Scripts\\streamlit.exe run app.py\n"
           "..\\.venv\\Scripts\\python.exe validator.py --lang python --file <file.py>\n\n"
           "# 5. Hướng A: thu thập CVE mới + đánh giá domain shift / zero-shot\n"
           "..\\.venv\\Scripts\\python.exe collect_cve.py\n"
           "..\\.venv\\Scripts\\python.exe eval_cve_new.py --run_model --beam_size 2\n\n"
           "# 6. Hướng B1: chuẩn bị prompt + chấm điểm (câu trả lời do subagent DeepSeek sinh)\n"
           "..\\.venv\\Scripts\\python.exe llm_benchmark.py --prepare\n"
           "..\\.venv\\Scripts\\python.exe llm_benchmark.py --score --dataset cve ^\n"
           "   --answers result\\llm_bench\\deepseek_cve.jsonl --label \"DeepSeek V4.1 Flash (subagent)\"\n"
           "..\\.venv\\Scripts\\python.exe llm_benchmark.py --score --dataset python_test50 ^\n"
           "   --answers result\\llm_bench\\deepseek_python_test50.jsonl --label \"DeepSeek V4.1 Flash (subagent)\"\n"
           "..\\.venv\\Scripts\\python.exe llm_benchmark.py --score_self")
    R.p("Ghi chú: các tệp CSV bằng chứng từ Google Drive đã được trích vào "
        "`ExploitGen/runs/<lang>/test_output/` (và `valid_hyp.csv`, `valid_ref.csv`); 6 tệp zip "
        "gốc (~6,27 GB) đã được chuyển ra ngoài thư mục nộp và `*.zip` được ignore trong "
        "`.gitignore`. Mã nguồn chính đã được đẩy lên GitHub tại "
        "`https://github.com/HLong145/NT521_project` (nhánh `main`, các "
        "commit `b79dd04`, `921a457`, `ae4b559`, `a4b5c07`).")

    R.h1("PHỤ LỤC B. CẤU TRÚC MÃ NGUỒN VÀ DỮ LIỆU")
    R.table(["Đường dẫn", "Nội dung"],
            [["`ExploitGen/model.py`", "Kiến trúc Seq2Seq/ExploitGen trên CodeBERT (đã sửa hard-code CUDA)"],
             ["`ExploitGen/train_exploitgen.py`", "Script huấn luyện CLI (early-stop, grad-accum, Colab)"],
             ["`ExploitGen/train_exploitgen_colab.ipynb`", "Notebook huấn luyện trên Google Colab"],
             ["`ExploitGen/metrics_rq1.py`", "Tính BLEU-4 theo protocol Paper Table 4 (`sentence_bleu` theo câu trên chuỗi ký tự, method1), ROUGE-W, EM; tham số hóa nguồn prediction, `--clean_pred`, `--merge`, đếm `TokenizeFail`"],
             ["`ExploitGen/Wilcoxon.py`", "Script Wilcoxon gốc của bài báo (chỉ 2 baseline CodeGPT-Adapted/CodeBERT, ROUGE-W/EM); giữ làm tham chiếu"],
             ["`ExploitGen/setup_tokenizer.py`", "Cài/compile grammar tree-sitter-python v0.21.0 cho code_tokenize 0.2.1"],
             ["`ExploitGen/decanonicalize_batch.py`", "Tái lập bước decanonicalize batch từ `test_hyp.csv` → `test_hyp_decanon.csv`"],
             ["`ExploitGen/error_analysis.py`", "Phân tích lỗi theo token; sinh `result/error_analysis.md`"],
             ["`ExploitGen/wilcoxon_rq1.py`", "Wilcoxon signed-rank RQ1: 18 test chính + 18 test self, Holm; sinh `result/wilcoxon_rq1.csv/.md`"],
             ["`ExploitGen/rq2_syntax.py`", "RQ2 (tự động): tỷ lệ syntax-valid fragment-tolerant/strict trên 2 ngôn ngữ; không human review"],
             ["`ExploitGen/rq3_length.py`", "RQ3: ROUGE-W theo bucket độ dài NL/mã, ngưỡng bài báo, Spearman"],
             ["`ExploitGen/collect_cve.py`", "Hướng A: thu thập 30 PoC CVE 2024–2026 từ Exploit-DB + CVE API"],
             ["`ExploitGen/eval_cve_new.py`", "Hướng A: thống kê domain shift và zero-shot eval (giữ model_metrics cũ nếu không `--run_model`)"],
             ["`ExploitGen/llm_benchmark.py`", "Hướng B1: chuẩn bị prompt, chấm điểm LLM và `--score_self`"],
             ["`ExploitGen/validator.py`", "Hướng B2: kiểm tra cú pháp + sandbox"],
             ["`ExploitGen/app.py`", "Ứng dụng Streamlit 6 tab + CLI smoke test (cảnh báo canonicalization fallback)"],
             ["`ExploitGen/demo_legacy_exploitgen.py`", "Demo console cũ — DEPRECATED, không sử dụng"],
             ["`ExploitGen/data/{python,assembly}/`", "Bộ dữ liệu gốc (train/dev/test.csv; reference RQ1 là cột `raw_code`)"],
             ["`ExploitGen/data/cve_new/`", "Bộ CVE mới: CSV 30 mẫu, PoC gốc, stats.json"],
             ["`ExploitGen/runs/<lang>/`", "Checkpoint (best-rouge) + test_output CSV + valid CSV"],
             ["`ExploitGen/result/RQ1_metrics.{csv,md}`", "Bảng RQ1 cuối cùng (8 mô hình × 2 ngôn ngữ)"],
             ["`ExploitGen/result/wilcoxon_rq1.{csv,md}`", "Kiểm định Wilcoxon RQ1: p thô, p Holm, đối chiếu Table 6 (18 test chính + 18 self)"],
             ["`ExploitGen/result/rq2_syntax.{csv,md}`", "Bảng RQ2 (tự động): syntax-valid 8 mô hình + reference"],
             ["`ExploitGen/result/rq3_length*`", "Bảng RQ3: theo độ dài chính xác, bucket, ngắn/dài + Spearman"],
             ["`ExploitGen/result/cve_new_analysis.{md,json}`", "Báo cáo Hướng A"],
             ["`ExploitGen/result/llm_bench/`", "Báo cáo Hướng B1, JSON metric, JSONL câu trả lời"]],
            "Cấu trúc các tệp chính trong kho mã (trích yếu).", widths=[5.4, 9.0], font_size=9.5, numbered=False)
