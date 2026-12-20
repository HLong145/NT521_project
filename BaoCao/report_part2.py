# -*- coding: utf-8 -*-
"""Phần 2 báo cáo: Chương 3 — Tái hiện RQ1 và phân tích lỗi."""


def chapter3(R):
    R.h1("CHƯƠNG 3. TÁI HIỆN RQ1 VÀ PHÂN TÍCH LỖI")

    # ------------------------------------------------------------------ 3.1
    R.h2("3.1. Môi trường thực nghiệm và dữ liệu")
    R.p("Môi trường huấn luyện là Google Colab (GPU), môi trường suy luận và đánh giá cục bộ "
        "là Windows với Python 3.10.11, PyTorch phiên bản CPU. Các thư viện chính được cố định "
        "phiên bản để bảo đảm tái lập (Bảng 3.1).")
    R.table(["Thành phần", "Phiên bản / cấu hình", "Vai trò"],
            [["Python", "3.10.11 (.venv)", "Môi trường chạy local"],
             ["PyTorch", "2.1.2 (local: CPU-only; Colab: GPU)", "Huấn luyện / suy luận"],
             ["Transformers", "4.21.0", "CodeBERT, tokenizer, mô hình Seq2Seq"],
             ["easy-rouge", "0.2.2", "Tính ROUGE-W"],
             ["NLTK", "3.10.3 (wordnet + omw-1.4)", "Corpus BLEU-4 + tokenize/canonicalization"],
             ["numpy / pandas / scipy", "1.26.4 / 2.1.4 / 1.15.3", "Xử lý dữ liệu, thống kê"],
             ["code_tokenize / tree-sitter", "0.2.1 / 0.21.3 + grammar tree-sitter-python v0.21.0", "Tokenize Python (đã sửa xung đột phiên bản — xem 3.5)"],
             ["Streamlit", "1.65.0", "Ứng dụng demo sáu tab"],
             ["python-docx / python-pptx", "1.2.0 / 1.0.2", "Sinh báo cáo DOCX và slide PPTX"],
             ["NASM (MSYS2)", "có sẵn trên máy local", "Kiểm tra cú pháp Assembly (validator)"],
             ["Docker (tuỳ chọn)", "docker.exe có; runtime chưa kiểm chứng", "Sandbox cách ly cho validator"]],
            "Môi trường và các thư viện chính dùng trong đồ án.", widths=[4.0, 5.3, 5.7], font_size=10)
    R.p("Bộ dữ liệu do bài báo cung cấp gồm bốn trường cho mỗi mẫu: `raw_nl` (mô tả gốc), "
        "`temp_nl` (mô tả canonical), `raw_code` (mã gốc) và `temp_code` (mã canonical). Dữ liệu "
        "được nhóm kiểm tra lại từ các tệp `.in`/`.out` gốc và file CSV; thống kê khớp với bài báo "
        "ở Bảng 3.2. Mô hình CodeBERT-base được tải từ `microsoft/codebert-base` (trọng số "
        "`pytorch_model.bin` khoảng 487 MB, tokenizer BPE có 50.265 token).", indent=True)
    R.table(["Ngôn ngữ", "Tập train", "Tập dev", "Tập test", "Tổng"],
            [["Assembly", "3.105", "305", "305", "3.715"],
             ["Python", "14.790", "375", "375", "15.540"],
             ["**Tổng**", "**17.895**", "**680**", "**680**", "**19.255**"]],
            "Thống kê bộ dữ liệu ExploitGen theo ngôn ngữ (số mẫu).", widths=[2.6, 2.8, 2.8, 2.8, 2.8],
            font_size=10.5)

    # ------------------------------------------------------------------ 3.2
    R.h2("3.2. Quy trình huấn luyện và đánh giá")
    R.p("Repo gốc của bài báo thiếu phần lớn mã nguồn tiền xử lý và script huấn luyện dùng được "
        "(file `run.py` còn trỏ tới đường dẫn máy tác giả). Nhóm đã dựng lại `utils/__init__.py` "
        "với `set_seed`, `read_examples`, `convert_examples_to_features` (tạo CLS/SEP, padding "
        "cứng theo `max_source_length` = 64) và viết `train_exploitgen.py` với giao diện dòng lệnh "
        "đầy đủ. Hai checkpoint cuối cùng được huấn luyện trên Google Colab theo notebook "
        "`train_exploitgen_colab.ipynb`: clone repo, cài thư viện, tải CodeBERT, huấn luyện "
        "Assembly rồi Python và lưu vào Google Drive.")
    R.code("python train_exploitgen.py --lang assembly \\\n"
           "  --data_dir ../data --model_path ../models/codebert-base \\\n"
           "  --output_dir runs/assembly --epochs 50 --batch_size 16 --eval_batch_size 32 \\\n"
           "  --lr 5e-5 --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42")
    R.p("Các siêu tham số chính: tối đa 50 epoch, batch size 16, learning rate 5×10⁻⁵, độ dài "
        "nguồn/đích tối đa 64 token, beam size 10 khi đánh giá; có tích lũy gradient cho trường "
        "hợp hết bộ nhớ GPU, early stopping sau 3 lần eval không cải thiện (theo ROUGE-W trên "
        "tập dev), lưu `checkpoint-last` và `checkpoint-best-rouge`. Hai tệp trọng số cuối cùng có cùng kích "
        "thước 1.226.836.091 byte (~1,17 GiB) cho Assembly và Python; liên kết Google Drive được "
        "ghi trong README để tái lập.")
    R.p("**Khác biệt so với bài báo (có thể góp phần giải thích mức self thấp hơn).** Nhóm khởi tạo từ "
        "`microsoft/codebert-base` thay vì FG-CodeBERT đã tiếp tục tiền huấn luyện trên mã, không "
        "có DAPT/TAPT và không huấn luyện hai giai đoạn như bài báo; ngoài ra siêu tham số của "
        "nhóm là learning rate 5×10⁻⁵ và batch size 16, còn bài báo dùng 4×10⁻⁵ và batch size 32. "
        "Vì vậy checkpoint tự huấn luyện có thể thấp hơn ExploitGen gốc; đây là các khác biệt "
        "quan sát được, chưa có ablation để tách riêng từng yếu tố. Mọi so sánh với dòng của bài "
        "báo được đọc là so sánh tham khảo trong điều kiện tái lập có giới hạn.")
    R.p("Khi đánh giá, checkpoint `checkpoint-best-rouge` được dùng để suy luận beam search trên "
        "tập test, sinh ra ba tệp: `test_hyp.csv` (mã canonical), `test_hyp_decanon.csv` (sau "
        "decanonicalize) và `test_ref.csv`; ngoài ra còn có dự đoán trên tập dev "
        "(`valid_hyp.csv`, `valid_ref.csv`). Nhóm lưu chúng trong `runs/<lang>/test_output/` kèm "
        "10 tệp CSV nguồn từ Google Drive; riêng log huấn luyện (loss theo epoch) không có trong "
        "kho mã nên báo cáo không đưa đường cong loss.")
    R.p("**Quy trình đánh giá RQ1.** `metrics_rq1.py` được tham số hóa để: (i) chạy lại các "
        "cột baseline từ `result/post_result/<lang>/<Model>_post.csv`, với reference là cột "
        "`raw_code` trong `data/<lang>/test.csv` (đã làm sạch/tokenize sẵn theo pipeline gốc); "
        "(ii) đánh giá thêm một cột mới từ thư mục dự đoán ngoài bằng `--pred_dir`, `--pred_file`, "
        "`--label`, `--merge` (và `--clean_pred` để đưa prediction qua `clean_code` trước khi "
        "chấm). ROUGE-W và EM tính bằng `utils.eval.evaluate_list` của repo gốc nên so trực tiếp "
        "được với Paper Table 4; riêng BLEU-4 dùng `nltk.corpus_bleu` smoothing method4 do nhóm "
        "tự tính vì bài báo không công bố script BLEU — cột này chỉ so sánh tương đối giữa các "
        "mô hình, không ghi là số liệu của bài báo. Chạy lại `metrics_rq1.py` tái lập đúng các "
        "tệp `result/RQ1_metrics.csv/.md` đã lưu. Lệnh tái lập được đặt trong Phụ lục A.")

    # ------------------------------------------------------------------ 3.3
    R.h2("3.3. Kết quả RQ1")
    R.p("Bảng 3.3 và 3.4 trình bày kết quả trên hai ngôn ngữ theo cùng ba độ đo BLEU-4, ROUGE-W "
        "và EM. Bảy dòng đầu là `post_result` gốc của tác giả được nhóm tính lại bằng "
        "`metrics_rq1.py` với reference `test.csv` cột `raw_code`; dòng cuối là mô hình do nhóm "
        "tự huấn luyện, đánh giá đúng pipeline (`test_hyp_decanon.csv` → `clean_code` → so với "
        "`raw_code`). Cột BLEU-4 là NLTK nhóm tự tính (không phải BLEU của bài báo), còn "
        "ROUGE-W/EM dùng đúng `evaluate_list` của repo gốc. Vì vậy hàng ExploitGen trong hai "
        "bảng này được ghi là “tính lại”, không phải số nguyên văn của bài báo; Paper Table 4 "
        "ghi BLEU-4 của ExploitGen là 88,70 (Assembly) và 91,27 (Python), được đối chiếu ở "
        "Bảng 3.5. Hình 3.1 minh họa trực quan cùng số liệu.")
    asm_rows = [
        ["Seq2Seq", "33,03", "56,24", "32,13"],
        ["Transformer", "69,74", "59,43", "38,03"],
        ["CodeBERT", "81,70", "67,35", "51,80"],
        ["CodeGPT", "46,64", "66,51", "48,20"],
        ["CodeGPT_Adapted", "22,67", "68,61", "61,31"],
        ["DualSC", "75,70", "64,70", "50,16"],
        ["ExploitGen (tính lại)", "91,65", "74,25", "66,89"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**85,96**", "**70,54**", "**55,08**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], asm_rows,
            "RQ1 — Assembly, N = 305 (7 dòng đầu tính lại từ post_result; dòng cuối là mô hình tự "
            "huấn luyện; BLEU-4 dùng NLTK nhóm tự tính).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    py_rows = [
        ["Seq2Seq", "41,10", "60,13", "37,33"],
        ["Transformer", "57,77", "63,11", "41,07"],
        ["CodeBERT", "73,43", "72,79", "59,47"],
        ["CodeGPT", "53,72", "67,19", "48,80"],
        ["CodeGPT_Adapted", "68,24", "71,52", "62,67"],
        ["DualSC", "63,82", "67,16", "53,87"],
        ["ExploitGen (tính lại)", "78,44", "75,68", "70,93"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**73,45**", "**70,69**", "**54,67**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], py_rows,
            "RQ1 — Python, N = 375 (7 dòng đầu tính lại từ post_result; dòng cuối là mô hình tự "
            "huấn luyện; BLEU-4 dùng NLTK nhóm tự tính).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    cmp_rows = []
    for lang_name, paper_vals, ours in [
        ("ASM", [("Seq2Seq", 64.67, 56.43, 32.46), ("Transformer", 70.40, 59.62, 38.36),
                 ("CodeBERT", 81.55, 67.37, 51.80), ("CodeGPT", 72.05, 66.70, 48.52),
                 ("CodeGPT_Adapted", 80.70, 68.62, 61.31), ("DualSC", 75.83, 64.89, 50.49),
                 ("ExploitGen", 88.70, 74.25, 66.89)],
         [("Seq2Seq", 33.03, 56.24, 32.13), ("Transformer", 69.74, 59.43, 38.03),
          ("CodeBERT", 81.70, 67.35, 51.80), ("CodeGPT", 46.64, 66.51, 48.20),
          ("CodeGPT_Adapted", 22.67, 68.61, 61.31), ("DualSC", 75.70, 64.70, 50.16),
          ("ExploitGen", 91.65, 74.25, 66.89)]),
        ("PY", [("Seq2Seq", 69.92, 60.18, 37.33), ("Transformer", 75.23, 63.21, 41.07),
                ("CodeBERT", 87.93, 72.73, 59.47), ("CodeGPT", 79.36, 67.10, 48.80),
                ("CodeGPT_Adapted", 86.62, 71.40, 62.67), ("DualSC", 80.29, 67.17, 53.87),
                ("ExploitGen", 91.27, 75.68, 70.93)],
         [("Seq2Seq", 41.10, 60.13, 37.33), ("Transformer", 57.77, 63.11, 41.07),
          ("CodeBERT", 73.43, 72.79, 59.47), ("CodeGPT", 53.72, 67.19, 48.80),
          ("CodeGPT_Adapted", 68.24, 71.52, 62.67), ("DualSC", 63.82, 67.16, 53.87),
          ("ExploitGen", 78.44, 75.68, 70.93)]),
    ]:
        for (m, pb, pr, pe), (_, ob, or_, oe) in zip(paper_vals, ours):
            cmp_rows.append([f"{lang_name} · {m}", f"{pb:.2f}", f"{pr:.2f}", f"{pe:.2f}",
                             f"{ob:.2f}", f"{or_:.2f}", f"{oe:.2f}"])
    R.table(["Mô hình", "Paper BLEU-4", "Paper ROUGE-W", "Paper EM",
             "Nhóm BLEU-4", "Nhóm ROUGE-W", "Nhóm EM"], cmp_rows,
            "Đối chiếu Paper Table 4 với số nhóm tính lại từ post_result: ROUGE-W/EM khớp gần "
            "(lệch ≤ 0,33 điểm do làm tròn/tiền xử lý), BLEU-4 khác do implementation NLTK của nhóm.",
            widths=[2.8, 1.75, 1.85, 1.55, 1.75, 1.85, 1.55], font_size=8.6, header_size=8.6)
    R.figure("fig_rq1_metrics.png",
             "So sánh ba độ đo RQ1 giữa 7 dòng mô hình (6 baseline + ExploitGen tính lại từ "
             "post_result) và ExploitGen nhóm tự huấn luyện; BLEU-4 là NLTK nhóm tự tính.",
             width_cm=15.6)
    R.p("**Nhận xét về Assembly.** Mô hình do nhóm tự huấn luyện đạt 85,96 BLEU-4, 70,54 ROUGE-W "
        "và 55,08 EM, xếp thứ hai ở BLEU-4/ROUGE-W (chỉ sau ExploitGen tính lại từ post_result: "
        "91,65 / 74,25; Paper Table 4 ghi BLEU 88,70 do dùng implementation khác) nhưng xếp thứ ba ở "
        "EM, sau cả CodeGPT_Adapted (61,31). Nói cách khác, mô hình "
        "tự huấn luyện vượt toàn bộ 6 baseline ở BLEU-4/ROUGE-W nhưng **không** vượt "
        "CodeGPT_Adapted ở độ khớp tuyệt đối; nhồi thêm ngữ cảnh encoding không đồng nghĩa với "
        "tăng EM. Đây là điểm khác với kết luận sơ bộ trước đó của nhóm và đã được sửa lại trong "
        "kế hoạch và báo cáo này.")
    R.p("**Nhận xét về Python.** Mô hình tự huấn luyện đạt 73,45 BLEU-4 (NLTK), 70,69 ROUGE-W và "
        "54,67 EM. Theo BLEU-4 nhóm tính, mô hình xếp thứ hai (sau ExploitGen tính lại 78,44, chỉ hơn "
        "CodeBERT 0,02 điểm); theo ROUGE-W và EM, mô hình xếp thứ tư, thấp hơn ExploitGen tính lại "
        "(75,68 / 70,93) và các baseline CodeBERT/CodeGPT_Adapted. Khoảng cách này có thể "
        "liên quan tới khác biệt huấn luyện đã nêu ở Mục 3.2 (chưa có ablation để tách riêng từng "
        "yếu tố): nhóm dùng `microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT, "
        "không có two-stage training, và dùng lr 5×10⁻⁵ / batch 16 thay vì 4×10⁻⁵ / batch 32 của "
        "bài báo. Bước decanonicalize có khôi phục định "
        "danh/literal từ `slot_map`, nhưng EM vẫn thấp hơn paper 16,26 điểm, cho thấy cấu trúc "
        "mã sinh ra còn nhiều sai lệch chứ không phải chỉ do khôi phục tên.")
    R.p("**Độ tin cậy của phép so sánh.** Hai nguồn số liệu khác nhau: 7 dòng đầu là "
        "`post_result` của tác giả được nhóm tính lại; dòng cuối do nhóm chạy suy luận bằng "
        "checkpoint tự huấn luyện trên cùng tập test. Với baseline, ROUGE-W/EM khớp Paper Table 4 "
        "ở mức làm tròn, còn BLEU-4 lệch đáng kể vì bài báo không công bố script BLEU và nhóm "
        "dùng NLTK smoothing method4; do đó không thể so BLEU của nhóm với BLEU trong paper. "
        "Nhóm không huấn luyện lại 6 baseline vì giới hạn ngân sách GPU; checkpoint self cũng "
        "khác cấu hình tiền huấn luyện/siêu tham số so với paper. Hạn chế này được nêu ở Chương 6.")

    # ------------------------------------------------------------------ 3.4
    R.h2("3.4. Phân tích lỗi")
    R.p("Sau khi có dự đoán decanonicalize, nhóm xây dựng `error_analysis.py` để so từng cặp "
        "(mã tham chiếu, mã sinh ra) theo token, bỏ khác biệt khoảng trắng, và phân loại các mẫu "
        "không khớp bằng `difflib.SequenceMatcher` trên hai chuỗi token. Ổn định hóa dấu nháy "
        "đơn/kép và xóa khoảng trắng bên trong literal trước khi so. Một mẫu có thể thuộc nhiều "
        "nhóm lỗi. Ngoài EM theo pipeline (khớp tuyệt đối sau `clean_code`), script báo cáo thêm "
        "EM token (không phân biệt khoảng trắng).")
    R.table(["Nhóm lỗi (Assembly)", "Số mẫu", "% trên mẫu sai", "Ví dụ điển hình"],
            [["Thiếu token (lệnh/toán hạng)", "38", "27,9%", "thiếu `bl`, `jz`, `[`"],
             ["Thừa token (lệnh/toán hạng)", "31", "22,8%", "thừa dấu phẩy, `1`, `byte`"],
             ["Sai thanh ghi (register)", "26", "19,1%", "`ecx` → `eax`, `cl` → `bl`"],
             ["Sai lệnh nhảy / nhãn đích", "13", "9,6%", "`shellcode` → `port` (nhãn)"],
             ["Sai hằng số / immediate", "5", "3,7%", "`\\xaa` → `h` / `ª`"],
             ["Thừa lệnh nhảy", "4", "2,9%", "dư nhãn sau `call`"],
             ["**Tổng số mẫu sai**", "**136 / 305**", "**44,6%**", "EM token = 55,41% (169/305)"]],
            "Phân loại lỗi Assembly của ExploitGen tự huấn luyện (N = 305, 136 mẫu sai; đa nhãn).",
            widths=[4.8, 2.0, 2.5, 5.3], font_size=9.9)
    R.table(["Nhóm lỗi (Python)", "Số mẫu", "% trên mẫu sai", "Ví dụ điển hình"],
            [["Sai literal (chuỗi/số/hex)", "78", "46,4%", "`b\"\\x0d...\"` → `b'\\xae...'`"],
             ["Sai tên biến/hàm (identifier)", "72", "42,9%", "`b` → `bytes`, `hex` → `unhexlify`"],
             ["Thiếu token", "37", "22,0%", "thiếu `)`, `import`, biến trung gian"],
             ["Thừa token", "21", "12,5%", "thừa `\\x31`, dấu ngoặc"],
             ["Sai cấu trúc điều khiển", "2", "1,2%", "`break` → `sys.exit()`"],
             ["**Tổng số mẫu sai**", "**168 / 375**", "**44,8%**", "EM token = 55,20% (207/375)"]],
            "Phân loại lỗi Python của ExploitGen tự huấn luyện (N = 375, 168 mẫu sai; đa nhãn).",
            widths=[4.8, 2.0, 2.5, 5.3], font_size=9.9)
    R.figure("fig_error_analysis.png",
             "Phân bố nhóm lỗi theo token của mô hình tự huấn luyện trên hai ngôn ngữ.", width_cm=15.8)
    R.p("**Quan sát chính.** Với Assembly, lỗi tập trung vào token cấu trúc (thiếu/thừa lệnh, "
        "sai thanh ghi, nhãn nhảy) — phản ánh việc giới hạn 64 token cắt mất các shellcode dài "
        "và mô hình buộc phải “lược” token. Cặp thay thế phổ biến gồm `shellcode` → `port` (9 "
        "lần), `decode` → `decrypt` (5), `ecx` → `eax` (5), `cl` → `bl` (4): các tên nhãn bị "
        "nhầm lẫn giữa những mẫu có cấu trúc tương tự. Với Python, hai nhóm chiếm gần 90% mẫu "
        "sai là sai literal (46,4%) và sai định danh (42,9%): mô hình sinh đúng khung cấu trúc "
        "nhưng chọn sai chuỗi byte hoặc tên hàm (ví dụ `b` → `bytes`, `)` → `\\x31`). Điều này "
        "nhất quán với nhận xét rằng BLEU-4 tăng nhờ khôi phục literal từ NL, còn EM không tăng "
        "vì chỉ cần một literal sai là mẫu đã không khớp.")
    R.note("Lưu ý về EM Python:", "EM theo pipeline là 54,67% (205/375, khớp tuyệt đối sau "
           "`clean_code`), trong khi EM token là 55,20% (207/375). Chênh lệch 2 mẫu còn lại do "
           "22/375 snippet không parse được bằng tree-sitter nên được giữ nguyên chuỗi gốc "
           "(`TokenizeFail = 22`, không fallback âm thầm). Tokenizer đã được pin đúng bộ "
           "`tree-sitter==0.21.3` + `code_tokenize==0.2.1` + grammar `tree-sitter-python v0.21.0` "
           "(`setup_tokenizer.py`); bảng RQ1 dùng EM pipeline để nhất quán với các cột baseline, "
           "EM token báo cáo song song.")

    # ------------------------------------------------------------------ 3.5
    R.h2("3.5. Các phát hiện kỹ thuật khi tái lập")
    R.p("Quá trình tái lập phát hiện một số vấn đề trong mã nguồn và môi trường gốc. Bảng 3.8 "
        "tóm tắt nguyên nhân, cách xử lý và ảnh hưởng; các sửa đổi đều được commit vào kho mã.")
    R.table(["#", "Vấn đề phát hiện", "Cách xử lý của nhóm", "Ảnh hưởng / ghi chú"],
            [["1", "`model.py` mã hóa cứng `torch.cuda` ở 3 chỗ (tensor `zero` trong nhánh "
                   "predict, `Beam.tt = torch.cuda`, `torch.load` không có `map_location`), "
                   "nhưng PyTorch local chỉ có CPU.",
              "Chuyển sang `device` của encoder: tạo tensor `zero` theo `encoder_output.device`, "
              "truyền `device` vào `Beam`, `torch.load(..., map_location=self.device)`.",
              "Nhờ đó beam search và demo chạy được trên CPU; trước khi sửa, test/predict lỗi."],
             ["2", "`clean_code_python` gọi `code_tokenize` 0.2.1 kèm `tree_sitter` 0.26.0 → "
                   "`AttributeError: type object 'tree_sitter.Language' has no attribute "
                   "'build_library'`; hàm bắt Exception và fallback âm thầm về chuỗi thô (còn "
                   "mutate dấu nháy trước khi tokenize).",
              "Pin `tree-sitter==0.21.3` + `code_tokenize==0.2.1` + grammar `tree-sitter-python "
              "v0.21.0` (`setup_tokenizer.py`); sửa `clean_code` trả nguyên chuỗi gốc khi lỗi; "
              "`metrics_rq1.py` đếm `TokenizeFail` và raise nếu > 50% dòng thất bại.",
              "Self Python từ 30,01 / 60,53 / 36,27 lên 73,45 / 70,69 / 54,67; baseline Python "
              "tính đúng với `test.csv` `raw_code`; còn 22/375 dòng fallback được ghi rõ."],
             ["3", "Repo gốc thiếu các hàm đọc dữ liệu (`utils/__init__.py` trống), `run.py` "
                   "trỏ đường dẫn `/home/yangguang/...` không dùng được.",
              "Viết lại `set_seed`, `read_examples`, `convert_examples_to_features`; tạo "
              "`train_exploitgen.py` gọn, có CLI và early stopping.",
              "Toàn bộ pipeline huấn luyện chạy được trên Colab và mô tả bằng notebook."],
             ["4", "`metrics_rq1.py` ban đầu chỉ đọc `result/post_result/`, không có tham số "
                   "truyền thư mục dự đoán ngoài.",
              "Thêm `--pred_dir`, `--pred_file`, `--label`, `--merge`; ghi chú nguồn cột tự "
              "huấn luyện trong tệp Markdown sinh ra.",
              "Số liệu RQ1 tái lập trọn vẹn, dễ kiểm chứng; cột (self) được đánh dấu rõ nguồn."],
             ["5", "Residual connection bị viết cứng ở `model.py` (dòng ~128) `encoder_output = "
                   "raw_source_outputs + encoder_output`; `train_exploitgen.py` cố định "
                   "`layer_attention=True, fusion=True, l2_norm=True`.",
              "Ghi nhận là lỗi thiết kế chặn ablation; đề xuất thêm cờ `--input_format`, "
              "`--no_attention`, `--no_fusion`, `--no_l2_norm`, `--no_residual` trong hướng phát triển.",
              "Là lý do trực tiếp khiến các ablation RQ4/RQ5 chưa thể chạy trong khuôn khổ đồ án."],
             ["6", "`demo_exploitgen.py` cũ mô phỏng slot map bằng regex/dict viết tay và in "
                   "kết luận Wilcoxon cứng (`p < 0.001`) khi thiếu scipy.",
              "Đổi tên thành `demo_legacy_exploitgen.py`, đánh dấu DEPRECATED trong README; "
              "`app.py` gọi `utils/OurCanonical.py` thật cho canonicalize/decanonicalize và "
              "không hiển thị bảng Wilcoxon nếu chưa chạy kiểm định.",
              "Loại bỏ rủi ro trình bày số liệu chưa kiểm chứng trong demo."],
             ["7", "Môi trường bị chặn proxy khi tải dữ liệu NLTK; thiếu `wordnet`/`omw-1.4` "
                   "khiến `OurCanonical.stdz_intent` trả về slot rỗng.",
              "Chạy `nltk.downloader wordnet omw-1.4` với `NLTK_ALLOW_PROXIED_URLOPEN=1`; ghi "
              "hướng dẫn vào README; `app.py` hiển thị cảnh báo rõ nếu canonicalization fallback.",
              "Canonicalization hoạt động đầy đủ trên mọi mẫu Python."],
             ["8", "`model.py` gọi `evaluate_list(csv_ref_list, csv_hyp_list)` sai thứ tự trong "
                   "khi `utils/eval.py` định nghĩa `evaluate_list(prediction, ground_truth)`; "
                   "chọn `checkpoint-best-rouge` theo dev ROUGE-W bị tính ngược chiều.",
              "Đổi cả hai lời gọi thành `evaluate_list(csv_hyp_list, csv_ref_list)`; bổ sung "
              "`decanonicalize_batch.py` để tái lập bước decanonicalize batch.",
              "Metric dev đúng chiều; quy trình đánh giá self tái lập được từ `test_hyp.csv`."]],
            "Các phát hiện kỹ thuật khi tái lập ExploitGen và cách xử lý của nhóm.",
            widths=[0.5, 4.7, 4.7, 4.6], font_size=9.2, header_size=9.5)

    # ------------------------------------------------------------------ 3.6
    R.h2("3.6. Phạm vi chưa thực hiện: RQ2–RQ6")
    R.p("Nhóm quyết định chỉ tái hiện đầy đủ **RQ1** và ghi nhận **RQ2–RQ6** chưa hoàn thành "
        "trong khuôn khổ đồ án, vì các lý do sau được nêu minh bạch:")
    R.bullets([
        "**RQ2 (cú pháp và ngữ nghĩa):** bài báo kiểm chứng cú pháp bằng phân tích tĩnh và đánh "
        "giá ngữ nghĩa bằng human evaluation (Fig. 9). Nhóm chưa tổ chức human evaluation; "
        "validator hai lớp ở Chương 4 cung cấp tín hiệu syntax-valid (76,8% Python, 56,07% "
        "Assembly) nhưng không thay thế đánh giá ngữ nghĩa của con người.",
        "**RQ3 (ảnh hưởng độ dài NL/mã):** bài báo phân tích ROUGE-W theo các khoảng độ dài "
        "(Fig. 10). Nhóm chưa chạy phân tích theo bucket độ dài in-domain; phân tích domain "
        "shift trên 30 CVE dài (Mục 4.1) chỉ là bằng chứng bổ sung ngoài miền, không thay thế RQ3.",
        "**RQ4 (định dạng đầu vào):** cần huấn luyện 3 biến thể Raw→Raw, Raw→Temp, Temp→Temp "
        "cho mỗi ngôn ngữ (Table 7); `train_exploitgen.py` chưa có cờ chọn định dạng đầu vào; "
        "ước tính thêm khoảng 4–6,5 giờ GPU cho hai ngôn ngữ.",
        "**RQ5 (Semantic Attention và Fusion):** cần 3 biến thể kiến trúc (chỉ SEM, chỉ FUS, "
        "không cả hai) cho mỗi ngôn ngữ (Table 8); script cố định `layer_attention=True, "
        "fusion=True, l2_norm=True`, đồng thời residual bị viết cứng trong `model.py`; ước tính "
        "khoảng 12–20 giờ GPU trên Colab/Kaggle.",
        "**RQ6 (Adaptive Pretraining và Two-Stage Training):** cần tiền huấn luyện thích ứng "
        "FG-CodeBERT (DAPT trên SPoC + TAPT trên 346.859 cặp) và huấn luyện hai giai đoạn "
        "(Table 9), vượt ngân sách GPU/thời gian; checkpoint self hiện dùng "
        "`microsoft/codebert-base` không qua APT/TST.",
        "**Giới hạn ngân sách/thời gian:** cộng gộp RQ4–RQ6 (ước tính ≥16–26 giờ GPU, chưa kể "
        "RQ2 human evaluation và RQ6 pretraining quy mô lớn) vượt khung thời gian; nhóm ưu tiên "
        "RQ1 và các hướng mở rộng TC4 có giá trị trực tiếp. Báo cáo nêu rõ đây là **phạm vi chưa "
        "hoàn thành**, không phải kết quả đã làm.",
    ])
    R.p("Quy trình đề xuất nếu tiếp tục: (1) bổ sung cờ `--input_format` (raw/temp/dual) và "
        "`--no_attention`, `--no_fusion`, `--no_l2_norm` vào `train_exploitgen.py`/`model.py`; "
        "(2) huấn luyện các biến thể RQ4/RQ5 với cùng siêu tham số và early-stopping (không giảm "
        "epoch để bảo đảm công bằng); (3) đánh giá bằng `metrics_rq1.py` với tham số `--label` "
        "cho từng biến thể và chạy lại `Wilcoxon.py` (Table 6) khi có đủ dữ liệu; (4) với RQ2 tổ "
        "chức human evaluation theo mẫu Fig. 9; (5) viết báo cáo cập nhật bảng ablation và vẽ "
        "biểu đồ đóng góp thành phần.")
