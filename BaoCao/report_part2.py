# -*- coding: utf-8 -*-
"""Phần 2 báo cáo: Chương 3 — Tái hiện RQ1 và phân tích lỗi."""


def chapter3(R):
    R.h1("CHƯƠNG 3. TÁI HIỆN RQ1, RQ2 (TỰ ĐỘNG), RQ3 VÀ PHÂN TÍCH LỖI")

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
             ["NLTK", "3.10.3 (wordnet + omw-1.4)", "sentence_bleu (BLEU-4) + tokenize/canonicalization"],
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
        "chấm). ROUGE-W và EM tính bằng `utils.eval.evaluate_list` của repo gốc; BLEU-4 dùng "
        "protocol tái lập được của Paper Table 4 — trung bình cộng `nltk.sentence_bleu` trên "
        "từng câu (truyền chuỗi ký tự, trọng số đều 1–4-gram, smoothing "
        "`SmoothingFunction().method1`) — cho kết quả khớp Table 4 ở hầu hết các dòng (riêng "
        "dòng CodeGPT lệch do khác biệt dự đoán/phiên bản NLTK). Chạy lại `metrics_rq1.py` tái "
        "lập đúng các tệp `result/RQ1_metrics.csv/.md` đã lưu. Lệnh tái lập được đặt trong Phụ "
        "lục A.")

    # ------------------------------------------------------------------ 3.3
    R.h2("3.3. Kết quả RQ1")
    R.p("Bảng 3.3 và 3.4 trình bày kết quả trên hai ngôn ngữ theo cùng ba độ đo BLEU-4, ROUGE-W "
        "và EM. Bảy dòng đầu là `post_result` gốc của tác giả được nhóm tính lại bằng "
        "`metrics_rq1.py` với reference `test.csv` cột `raw_code` theo đúng protocol Paper Table "
        "4; dòng cuối là mô hình do nhóm tự huấn luyện, đánh giá đúng pipeline "
        "(`test_hyp_decanon.csv` → `clean_code` → so với `raw_code`). Cả ba cột của hàng "
        "ExploitGen khớp Paper Table 4 (88,70 / 74,25 / 66,89 trên Assembly và 91,27 / 75,68 / "
        "70,93 trên Python); đối chiếu toàn bộ 7 dòng ở Bảng 3.5. Hình 3.1 minh họa trực quan "
        "cùng số liệu.")
    asm_rows = [
        ["Seq2Seq", "64,60", "56,24", "32,13"],
        ["Transformer", "70,33", "59,43", "38,03"],
        ["CodeBERT", "81,55", "67,35", "51,80"],
        ["CodeGPT", "77,02", "66,51", "48,20"],
        ["CodeGPT_Adapted", "80,70", "68,61", "61,31"],
        ["DualSC", "75,76", "64,70", "50,16"],
        ["ExploitGen (tính lại)", "88,70", "74,25", "66,89"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**84,01**", "**70,54**", "**55,08**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], asm_rows,
            "RQ1 — Assembly, N = 305 (7 dòng đầu tính lại từ post_result theo protocol Paper "
            "Table 4; dòng cuối là mô hình tự huấn luyện).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    py_rows = [
        ["Seq2Seq", "69,92", "60,13", "37,33"],
        ["Transformer", "75,22", "63,11", "41,07"],
        ["CodeBERT", "87,93", "72,79", "59,47"],
        ["CodeGPT", "79,99", "67,19", "48,80"],
        ["CodeGPT_Adapted", "86,62", "71,52", "62,67"],
        ["DualSC", "80,28", "67,16", "53,87"],
        ["ExploitGen (tính lại)", "91,27", "75,68", "70,93"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**82,06**", "**70,69**", "**54,67**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], py_rows,
            "RQ1 — Python, N = 375 (7 dòng đầu tính lại từ post_result theo protocol Paper "
            "Table 4; dòng cuối là mô hình tự huấn luyện).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    cmp_rows = []
    for lang_name, paper_vals, ours in [
        ("ASM", [("Seq2Seq", 64.67, 56.43, 32.46), ("Transformer", 70.40, 59.62, 38.36),
                 ("CodeBERT", 81.55, 67.37, 51.80), ("CodeGPT", 72.05, 66.70, 48.52),
                 ("CodeGPT_Adapted", 80.70, 68.62, 61.31), ("DualSC", 75.83, 64.89, 50.49),
                 ("ExploitGen", 88.70, 74.25, 66.89)],
         [("Seq2Seq", 64.60, 56.24, 32.13), ("Transformer", 70.33, 59.43, 38.03),
          ("CodeBERT", 81.55, 67.35, 51.80), ("CodeGPT", 77.02, 66.51, 48.20),
          ("CodeGPT_Adapted", 80.70, 68.61, 61.31), ("DualSC", 75.76, 64.70, 50.16),
          ("ExploitGen", 88.70, 74.25, 66.89)]),
        ("PY", [("Seq2Seq", 69.92, 60.18, 37.33), ("Transformer", 75.23, 63.21, 41.07),
                ("CodeBERT", 87.93, 72.73, 59.47), ("CodeGPT", 79.36, 67.10, 48.80),
                ("CodeGPT_Adapted", 86.62, 71.40, 62.67), ("DualSC", 80.29, 67.17, 53.87),
                ("ExploitGen", 91.27, 75.68, 70.93)],
         [("Seq2Seq", 69.92, 60.13, 37.33), ("Transformer", 75.22, 63.11, 41.07),
          ("CodeBERT", 87.93, 72.79, 59.47), ("CodeGPT", 79.99, 67.19, 48.80),
          ("CodeGPT_Adapted", 86.62, 71.52, 62.67), ("DualSC", 80.28, 67.16, 53.87),
          ("ExploitGen", 91.27, 75.68, 70.93)]),
    ]:
        for (m, pb, pr, pe), (_, ob, or_, oe) in zip(paper_vals, ours):
            cmp_rows.append([f"{lang_name} · {m}", f"{pb:.2f}", f"{pr:.2f}", f"{pe:.2f}",
                             f"{ob:.2f}", f"{or_:.2f}", f"{oe:.2f}"])
    R.table(["Mô hình", "Paper BLEU-4", "Paper ROUGE-W", "Paper EM",
             "Nhóm BLEU-4", "Nhóm ROUGE-W", "Nhóm EM"], cmp_rows,
            "Đối chiếu Paper Table 4 với số nhóm tính lại từ post_result: ROUGE-W/EM khớp gần "
            "(lệch ≤ 0,33 điểm do làm tròn/tiền xử lý); BLEU-4 theo protocol paper khớp tuyệt "
            "đối hoặc lệch ≤ 0,07 điểm ở 12/14 dòng, riêng dòng CodeGPT lệch (Assembly 77,02 "
            "so với 72,05; Python 79,99 so với 79,36).",
            widths=[2.8, 1.75, 1.85, 1.55, 1.75, 1.85, 1.55], font_size=8.6, header_size=8.6)
    R.figure("fig_rq1_metrics.png",
             "So sánh ba độ đo RQ1 giữa 7 dòng mô hình (6 baseline + ExploitGen tính lại từ "
             "post_result) và ExploitGen nhóm tự huấn luyện; BLEU-4 theo protocol Paper Table 4.",
             width_cm=15.6)
    R.p("**Nhận xét về Assembly.** Mô hình do nhóm tự huấn luyện đạt 84,01 BLEU-4, 70,54 ROUGE-W "
        "và 55,08 EM, xếp thứ hai ở BLEU-4/ROUGE-W (chỉ sau ExploitGen tính lại: 88,70 / 74,25, "
        "khớp Paper Table 4) nhưng xếp thứ ba ở EM, sau cả CodeGPT_Adapted (61,31). So với "
        "ExploitGen của paper, mức thấp hơn lần lượt là 4,69 / 3,71 / 11,81 điểm. Nói cách khác, "
        "mô hình tự huấn luyện vượt toàn bộ 6 baseline ở BLEU-4/ROUGE-W nhưng **không** vượt "
        "CodeGPT_Adapted ở độ khớp tuyệt đối; nhồi thêm ngữ cảnh encoding không đồng nghĩa với "
        "tăng EM.")
    R.p("**Nhận xét về Python.** Mô hình tự huấn luyện đạt 82,06 BLEU-4, 70,69 ROUGE-W và "
        "54,67 EM, xếp thứ tư ở cả ba độ đo, sau ExploitGen tính lại (91,27 / 75,68 / 70,93), "
        "CodeBERT (87,93 / 72,79 / 59,47) và CodeGPT_Adapted (86,62 / 71,52 / 62,67); mức thấp "
        "hơn so với ExploitGen của paper là 9,21 / 4,99 / 16,26 điểm. Khoảng cách này có thể "
        "liên quan tới khác biệt huấn luyện đã nêu ở Mục 3.2 (chưa có ablation để tách riêng từng "
        "yếu tố): nhóm dùng `microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT, "
        "không có two-stage training, và dùng lr 5×10⁻⁵ / batch 16 thay vì 4×10⁻⁵ / batch 32 của "
        "bài báo. Bước decanonicalize có khôi phục định "
        "danh/literal từ `slot_map`, nhưng EM vẫn thấp hơn paper 16,26 điểm, cho thấy cấu trúc "
        "mã sinh ra còn nhiều sai lệch chứ không phải chỉ do khôi phục tên.")
    R.p("**Độ tin cậy của phép so sánh.** Hai nguồn số liệu khác nhau: 7 dòng đầu là "
        "`post_result` của tác giả được nhóm tính lại; dòng cuối do nhóm chạy suy luận bằng "
        "checkpoint tự huấn luyện trên cùng tập test. Với baseline, cả ba độ đo BLEU-4/ROUGE-W/EM "
        "đều khớp Paper Table 4 ở mức làm tròn (BLEU lệch ≤ 0,07 điểm ở 12/14 dòng, riêng "
        "CodeGPT lệch 4,97 điểm ở Assembly và 0,63 điểm ở Python do khác biệt dự đoán/phiên bản "
        "NLTK; ROUGE-W/EM lệch ≤ 0,33 điểm). Nhóm không huấn luyện lại 6 baseline vì giới hạn "
        "ngân sách GPU; checkpoint self cũng khác cấu hình tiền huấn luyện/siêu tham số so với "
        "paper. Hạn chế này được nêu ở Chương 6.")
    R.p("**Kiểm định thống kê (Wilcoxon).** Bài báo dùng Wilcoxon signed-rank paired cho RQ1 "
        "(Table 6) để so ExploitGen với ba baseline CodeGPT_Adapted, CodeBERT và Transformer trên "
        "cả ba độ đo (18 test cho hai ngôn ngữ). `Wilcoxon.py` gốc chỉ phủ hai baseline và chỉ "
        "tính ROUGE-W/EM từ `result/raw_result/`; nhóm bổ sung `wilcoxon_rq1.py` dùng đúng pipeline "
        "`metrics_rq1.py` (reference `test.csv` cột `raw_code`, `post_result` cho baseline), tính "
        "BLEU-4 cấp câu bằng NLTK `sentence_bleu` trên chuỗi ký tự, smoothing method1 (cùng protocol "
        "Paper Table 4), ROUGE-W/EM bằng `evaluate_single`, rồi gọi `scipy.stats.wilcoxon(..., "
        "zero_method='wilcox', alternative='two-sided')` trên từng cặp mẫu. Nhóm hiệu chỉnh "
        "Holm–Bonferroni riêng cho họ 18 test chính (ExploitGen) và 18 test bổ sung (ExploitGen "
        "self); mức ý nghĩa 0,05. Trung bình per-sample của cả ba độ đo khớp đúng `RQ1_metrics.csv` "
        "(ví dụ ExploitGen Assembly 88,70 / 74,25 / 66,89; Python 91,27 / 75,68 / 70,93; self "
        "84,01/82,06 BLEU-4), nên p-value đối chiếu trực tiếp được với Table 6.")
    R.table(["Ngôn ngữ · Baseline", "BLEU-4 (nhóm / paper)", "ROUGE-W (nhóm / paper)",
             "EM (nhóm / paper)"],
            [["ASM · CodeGPT_Adapted", "1,68e-05 / 1,68e-05", "4,69e-05 / 4,69e-05",
              "0,0527 / 0,05"],
             ["ASM · CodeBERT", "8,53e-09 / 8,53e-09", "3,28e-10 / 3,28e-10",
              "8,92e-09 / 8,92e-09"],
             ["ASM · Transformer", "1,15e-21 / 1,64e-21", "2,61e-20 / 4,29e-20",
              "2,95e-18 / 4,85e-18"],
             ["PY · CodeGPT_Adapted", "1,80e-05 / 1,84e-05", "2,68e-05 / 2,68e-05",
              "4,11e-04 / 4,11e-04"],
             ["PY · CodeBERT", "6,20e-05 / 6,20e-05", "3,98e-05 / 3,98e-05",
              "2,26e-07 / 2,26e-07"],
             ["PY · Transformer", "1,15e-25 / 1,15e-25", "1,45e-24 / 1,45e-24",
              "3,67e-24 / 3,67e-24"]],
            "Kiểm định Wilcoxon paired (hai phía) giữa ExploitGen và ba baseline trên từng mẫu "
            "(N = 305 Assembly, 375 Python); mỗi ô là p-value của nhóm / p-value Paper Table 6 "
            "(p thô; p hiệu chỉnh Holm trong `result/wilcoxon_rq1.md`).",
            widths=[3.7, 4.1, 4.1, 4.1], font_size=9.6, header_size=9.4)
    R.p("**Kết quả Wilcoxon.** 18/18 p-value chính khớp Table 6 ở mức làm tròn: ví dụ Python–"
        "CodeGPT_Adapted đạt 1,80e−5 / 2,68e−5 / 4,11e−4 so với paper 1,84e−5 / 2,68e−5 / 4,11e−4; "
        "Python–CodeBERT và Python–Transformer khớp tuyệt đối cả ba độ đo; Assembly–Transformer "
        "lệch nhẹ (1,15e−21 / 2,61e−20 / 2,95e−18 so với 1,64e−21 / 4,29e−20 / 4,85e−18) do khác "
        "biệt xử lý ties/phiên bản scipy nhưng cùng bậc ý nghĩa. Sau hiệu chỉnh Holm, **17/18 test "
        "chính đạt p < 0,05**; ngoại lệ duy nhất là Assembly–CodeGPT_Adapted–EM (p = 0,0527; Paper "
        "Table 6 ghi 0,05) nên ở mức ý nghĩa 0,05 nhóm không kết luận có ý nghĩa cho ô này. Với "
        "ExploitGen self, sau Holm chỉ khác biệt có ý nghĩa so với Transformer ở cả ba độ đo và cả "
        "hai ngôn ngữ, thêm Python–CodeBERT BLEU-4 (self thấp hơn: 82,06 so với 87,93; p Holm = "
        "0,040); các ô còn lại không đạt sau Holm (một số p thô < 0,05 nhưng p Holm > 0,05), phù "
        "hợp với việc xếp hạng self và hai baseline này sát nhau ở Bảng 3.3–3.4. Kết quả đầy đủ "
        "(18 test chính + 18 test self, p thô và p Holm) ở `result/wilcoxon_rq1.csv/.md`.")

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
    R.p("Quá trình tái lập phát hiện một số vấn đề trong mã nguồn và môi trường gốc. Bảng 3.9 "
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
              "Self Python từ 30,01 / 60,53 / 36,27 lên 82,06 / 70,69 / 54,67 (protocol Paper "
              "Table 4); baseline Python tính đúng với `test.csv` `raw_code`; còn 22/375 dòng "
              "fallback được ghi rõ."],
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
              "chỉ hiển thị số liệu có nguồn (không tự in kết luận kiểm định; kết quả Wilcoxon ở "
              "`result/wilcoxon_rq1.*`).",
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
    R.h2("3.6. RQ2 (phần tự động) — Độ đúng cú pháp")
    R.p("Theo phạm vi thống nhất của đồ án, nhóm **không tổ chức human review** và không đánh "
        "giá semantic correctness. RQ2 trong báo cáo này chỉ gồm kiểm tra cú pháp tự động trên "
        "từng prediction (mức dòng/fragment), không so trực tiếp với Fig. 9 của bài báo (bài báo "
        "đánh giá ở mức 20 chương trình đầy đủ mỗi ngôn ngữ, kết hợp phân tích tĩnh và 3 người "
        "review thủ công). Kết quả được sinh bởi `ExploitGen/rq2_syntax.py` trên cùng 8 mô hình "
        "và 2 ngôn ngữ của RQ1; dòng `Reference (raw_code)` là kiểm tra sức khỏe của checker trên "
        "mã tham chiếu.")
    R.p("**Cách kiểm tra.** Với Python, nhóm gọi `ast.parse` ở mức module (`Strict`). Vì test set "
        "gồm các dòng trích từ chương trình lớn (có `break`/`continue`/`return`/`yield`/`await` "
        "hoặc header khối chưa có thân), nhóm bọc snippet trong một hàm async + vòng lặp giả định "
        "và bổ sung `pass` cho khối thiếu thân rồi parse lại; nếu thành công thì ghi nhận "
        "`Syntax-valid` (fragment-tolerant). Với Assembly, nhóm chuẩn hóa literal `\\n` thành "
        "newline, gọi `nasm -f bin` với tiền tố `BITS 32`; nếu NASM chỉ báo lỗi `symbol ... not "
        "defined` (nhãn chưa định nghĩa trong fragment) thì coi là hợp lệ ở mức fragment. Cột "
        "`Strict` là số đoạn assemble hoàn chỉnh không cần bỏ qua lỗi nhãn. Cần phân biệt với "
        "`validator.py` ở Chương 4: validator đưa nguyên văn prediction (chưa chuẩn hóa `\\n`, "
        "không bọc fragment) cho `ast.parse`/`nasm`, nên cho tỷ lệ thấp hơn (76,80% Python và "
        "56,07% Assembly); hai bộ số trả lời hai câu hỏi khác nhau và đều được công bố.")
    asm_syntax_rows = [
        ["Seq2Seq", "305", "257", "84,26", "170", "55,74"],
        ["Transformer", "305", "263", "86,23", "164", "53,77"],
        ["CodeBERT", "305", "263", "86,23", "193", "63,28"],
        ["CodeGPT", "305", "247", "80,98", "180", "59,02"],
        ["CodeGPT_Adapted", "305", "287", "94,10", "211", "69,18"],
        ["DualSC", "305", "264", "86,56", "190", "62,30"],
        ["ExploitGen", "305", "281", "92,13", "202", "66,23"],
        ["**ExploitGen (self)**", "**305**", "**283**", "**92,79**", "**213**", "**69,84**"],
        ["Reference (raw_code)", "305", "301", "98,69", "227", "74,43"],
    ]
    R.table(["Mô hình", "N", "Syntax-valid", "Tỷ lệ (%)", "Strict", "Tỷ lệ strict (%)"],
            asm_syntax_rows,
            "RQ2 (tự động) — Assembly, N = 305. Syntax-valid: NASM chấp nhận sau chuẩn hóa `\\n` "
            "và bỏ qua lỗi nhãn chưa định nghĩa; Strict: assemble hoàn chỉnh.",
            widths=[4.3, 1.2, 1.8, 1.6, 1.4, 1.8], font_size=9.6, bold_rows=(7,))
    py_syntax_rows = [
        ["Seq2Seq", "375", "353", "94,13", "294", "78,40"],
        ["Transformer", "375", "352", "93,87", "290", "77,33"],
        ["CodeBERT", "375", "369", "98,40", "308", "82,13"],
        ["CodeGPT", "375", "365", "97,33", "301", "80,27"],
        ["CodeGPT_Adapted", "375", "363", "96,80", "298", "79,47"],
        ["DualSC", "375", "351", "93,60", "293", "78,13"],
        ["ExploitGen", "375", "365", "97,33", "304", "81,07"],
        ["**ExploitGen (self)**", "**375**", "**352**", "**93,87**", "**288**", "**76,80**"],
        ["Reference (raw_code)", "375", "373", "99,47", "309", "82,40"],
    ]
    R.table(["Mô hình", "N", "Syntax-valid", "Tỷ lệ (%)", "Strict", "Tỷ lệ strict (%)"],
            py_syntax_rows,
            "RQ2 (tự động) — Python, N = 375. Syntax-valid: `ast.parse` sau khi bọc fragment; "
            "Strict: parse trực tiếp ở mức module.",
            widths=[4.3, 1.2, 1.8, 1.6, 1.4, 1.8], font_size=9.6, bold_rows=(7,))
    R.figure("fig_rq2_syntax.png",
             "RQ2 (tự động): tỷ lệ syntax-valid fragment-tolerant và strict của 8 mô hình cùng "
             "mã tham chiếu trên hai ngôn ngữ; không có human review.", width_cm=15.8)
    R.p("**Kết quả.** Mô hình tự huấn luyện đạt 93,87% Python (352/375; strict 76,80%) và 92,79% "
        "Assembly (283/305; strict 69,84%). ExploitGen tính lại từ `post_result` đạt 97,33% và "
        "92,13%; mã tham chiếu đạt 99,47% và 98,69%. Trên Python, 6 baseline đều từ 93,60% đến "
        "98,40%, CodeBERT cao nhất; trên Assembly, các mô hình từ 80,98% đến 94,10%, "
        "CodeGPT_Adapted cao nhất. Mô hình nhóm chênh lệch nhỏ so với paper về cú pháp (Python thấp hơn "
        "3,46 điểm phần trăm, Assembly cao hơn 0,66 điểm phần trăm), nhưng đây không phải metric "
        "phân biệt tốt: Seq2Seq đạt 94,13% cú pháp Python nhưng BLEU-4 chỉ 69,92, còn "
        "CodeGPT_Adapted đạt 94,10% cú pháp Assembly nhưng BLEU-4 80,70, thấp hơn ExploitGen "
        "(88,70) và CodeBERT (81,55). Nói cách khác, đúng "
        "cú pháp là điều kiện cần nhưng chưa đủ để kết luận mã có nghĩa hoặc thực thi được.")
    R.p("**Hạn chế của RQ2.** Đánh giá ở mức dòng/fragment, không phải chương trình hoàn chỉnh; "
        "không có kiểm tra ngữ nghĩa, không có human review và không so sánh với Fig. 9. Vì vậy "
        "kết quả này chỉ trả lời câu hỏi “mã sinh ra có vượt kiểm tra cú pháp tĩnh hay không”, "
        "không kết luận về semantic correctness.")

    # ------------------------------------------------------------------ 3.7
    R.h2("3.7. RQ3 — Ảnh hưởng của độ dài NL và độ dài mã")
    R.p("Nhóm tái hiện tinh thần Fig. 10 của bài báo trên dữ liệu test in-domain bằng "
        "`ExploitGen/rq3_length.py`. Độ dài được đo bằng số token sau khi tách khoảng trắng trên "
        "`data/<lang>/test.csv` (dữ liệu đã tokenize sẵn). Với từng mẫu, ROUGE-W được tính bằng "
        "đúng `utils.eval.evaluate_single` như RQ1; `ExploitGen (self)` dùng prediction decanon "
        "đã qua `clean_code`, các baseline dùng `post_result` và cắt về N dòng đầu giống RQ1. "
        "Trung bình ROUGE-W toàn tập khớp đúng `result/RQ1_metrics.csv` (Assembly: ExploitGen "
        "74,25, self 70,54; Python: 75,68 và 70,69), xác nhận script dùng cùng công thức.")
    R.p("**Phân bố và ngưỡng.** Độ dài test rất lệch về mẫu ngắn: Python có NL trung vị 9 token "
        "(min/max 1/55), mã trung vị 5 (1/51); Assembly có NL trung vị 7 (1/34), mã trung vị 5 "
        "(2/652). Theo ngưỡng bài báo nêu (Python: NL hoặc mã ≤ 40 token; Assembly: NL ≤ 35, mã ≤ "
        "50), số mẫu vượt ngưỡng rất ít: Python NL > 40 là 2/375, mã > 40 là 1/375; Assembly NL "
        "> 35 là 0/305, mã > 50 là 16/305. Vì vậy bảng ngắn/dài và Spearman ρ dưới đây mang tính "
        "mô tả; nhóm không kiểm định ý nghĩa thống kê cho nhóm dài.")
    asm_len_rows = []
    # số lấy trực tiếp từ result/rq3_length_summary.csv
    asm_len_rows = [
        ["NL", "ExploitGen", "35", "305", "74,25", "0", "—", "−0,472"],
        ["NL", "CodeBERT", "35", "305", "67,35", "0", "—", "−0,333"],
        ["NL", "Transformer", "35", "305", "59,43", "0", "—", "−0,208"],
        ["NL", "ExploitGen (self)", "35", "305", "70,54", "0", "—", "−0,401"],
        ["Mã", "ExploitGen", "50", "289", "75,23", "16", "56,52", "−0,657"],
        ["Mã", "CodeBERT", "50", "289", "67,98", "16", "56,04", "−0,469"],
        ["Mã", "Transformer", "50", "289", "60,98", "16", "31,53", "−0,259"],
        ["Mã", "ExploitGen (self)", "50", "289", "71,53", "16", "52,71", "−0,523"],
    ]
    R.table(["Trục", "Mô hình", "Ngưỡng", "N ngắn", "ROUGE-W ngắn", "N dài", "ROUGE-W dài",
             "Spearman ρ"], asm_len_rows,
            "RQ3 — Assembly, N = 305: ROUGE-W trung bình nhóm ngắn/dài theo ngưỡng bài báo và "
            "tương quan Spearman giữa độ dài với ROUGE-W từng mẫu.",
            widths=[0.9, 3.1, 1.1, 1.2, 1.8, 1.1, 1.7, 1.5], font_size=9.3, header_size=9.2)
    py_len_rows = [
        ["NL", "ExploitGen", "40", "373", "75,81", "2", "51,42", "−0,439"],
        ["NL", "CodeBERT", "40", "373", "72,89", "2", "53,85", "−0,348"],
        ["NL", "Transformer", "40", "373", "63,14", "2", "58,38", "−0,300"],
        ["NL", "ExploitGen (self)", "40", "373", "70,78", "2", "53,55", "−0,410"],
        ["Mã", "ExploitGen", "40", "374", "75,79", "1", "36,49", "−0,683"],
        ["Mã", "CodeBERT", "40", "374", "72,88", "1", "38,45", "−0,574"],
        ["Mã", "Transformer", "40", "374", "63,14", "1", "50,40", "−0,474"],
        ["Mã", "ExploitGen (self)", "40", "374", "70,77", "1", "40,73", "−0,402"],
    ]
    R.table(["Trục", "Mô hình", "Ngưỡng", "N ngắn", "ROUGE-W ngắn", "N dài", "ROUGE-W dài",
             "Spearman ρ"], py_len_rows,
            "RQ3 — Python, N = 375: ROUGE-W trung bình nhóm ngắn/dài theo ngưỡng bài báo và "
            "tương quan Spearman giữa độ dài với ROUGE-W từng mẫu.",
            widths=[0.9, 3.1, 1.1, 1.2, 1.8, 1.1, 1.7, 1.5], font_size=9.3, header_size=9.2)
    R.figure("fig_rq3_length.png",
             "RQ3: ROUGE-W theo bucket độ dài NL và mã (10 token) cho ExploitGen, CodeBERT, "
             "Transformer và ExploitGen (self); chỉ vẽ bucket có n ≥ 5, các bucket nhỏ được giữ "
             "trong `result/rq3_length_bins.csv`.", width_cm=15.8)
    R.p("**Kết quả.** Hệ số Spearman ρ đều âm trên cả hai ngôn ngữ và hai trục: ExploitGen đạt "
        "−0,439 (Python NL), −0,683 (Python mã), −0,472 (Assembly NL), −0,657 (Assembly mã); "
        "self đạt −0,410, −0,402, −0,401, −0,523; CodeBERT và Transformer cũng âm nhưng nhỏ hơn "
        "về độ lớn. Điều này nhất quán với xu hướng bài báo: mô tả và mã càng dài thì ROUGE-W "
        "càng giảm. Ở nhóm ngắn, ExploitGen đạt 75,81 (Python NL), 75,79 (Python mã), 74,25 "
        "(Assembly NL) và 75,23 (Assembly mã); ở nhóm dài tương ứng giảm còn 51,42 / 36,49 / — / "
        "56,52 (số mẫu dài rất nhỏ, riêng Assembly mã có 16 mẫu). Trên biểu đồ bucket, ExploitGen "
        "dẫn đầu ở phần lớn bucket có n ≥ 5; self thấp hơn ExploitGen và thường thấp hơn hoặc "
        "gần CodeBERT tùy bucket; bucket Python mã 21–30 (n = 5) có thứ tự đảo nhưng mẫu quá nhỏ "
        "để kết luận.")
    R.p("**Nhận xét.** Kết quả RQ3 xác nhận hướng quan hệ của bài báo nhưng không thể kiểm chứng "
        "chính xác các ngưỡng 40/40/35/50 vì test in-domain gần như chỉ có mẫu ngắn. Phân tích "
        "domain shift trên 30 CVE dài (Mục 4.1: mã trung vị 512 token, gấp ~46 lần test, 100% "
        "vượt 64 token, EM = 0%) là bằng chứng bổ sung ngoài miền, cùng chiều với nhận định "
        "“mã dài làm chất lượng giảm mạnh”.")

    # ------------------------------------------------------------------ 3.8
    R.h2("3.8. Phạm vi chưa thực hiện: RQ4–RQ6 và phần ngữ nghĩa của RQ2")
    R.p("Nhóm đã tái hiện RQ1, hoàn thành RQ2 ở mức kiểm tra cú pháp tự động (không human review "
        "theo phạm vi thống nhất) và RQ3 ở mức phân tích mô tả trên dữ liệu in-domain. Các phần "
        "còn lại chưa thực hiện trong khuôn khổ đồ án:")
    R.bullets([
        "**RQ2 — ngữ nghĩa:** chưa đánh giá semantic correctness, chưa đánh giá ở mức chương "
        "trình đầy đủ (20 chương trình/ngôn ngữ như Fig. 9) và theo phạm vi thống nhất không tổ "
        "chức human review. Kết quả 3.6 chỉ là syntactic validity tự động, không thay thế đánh "
        "giá ngữ nghĩa.",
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
        "RQ6 pretraining quy mô lớn) vượt khung thời gian; nhóm ưu tiên RQ1, phần RQ2 tự động, "
        "RQ3 và các hướng mở rộng TC4 có giá trị trực tiếp. Báo cáo nêu rõ đây là **phạm vi "
        "chưa hoàn thành**, không phải kết quả đã làm.",
    ])
    R.p("Quy trình đề xuất nếu tiếp tục: (1) bổ sung cờ `--input_format` (raw/temp/dual) và "
        "`--no_attention`, `--no_fusion`, `--no_l2_norm` vào `train_exploitgen.py`/`model.py`; "
        "(2) huấn luyện các biến thể RQ4/RQ5 với cùng siêu tham số và early-stopping (không giảm "
        "epoch để bảo đảm công bằng); (3) đánh giá bằng `metrics_rq1.py` với tham số `--label` "
        "cho từng biến thể và chạy lại `wilcoxon_rq1.py` (mở rộng cho biến thể ablation và hiệu "
        "chỉnh đa so sánh) khi có đủ dữ liệu; (4) với RQ2, "
        "nếu mở rộng, bổ sung đánh giá mức chương trình đầy đủ và kiểm thử ngữ nghĩa bằng thực "
        "thi sandbox thay vì human review; (5) viết báo cáo cập nhật bảng ablation và vẽ biểu "
        "đồ đóng góp thành phần.")
