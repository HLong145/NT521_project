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
             ["code_tokenize / tree-sitter", "0.2.1 / 0.26.0", "Tokenize Python (có cảnh báo tương thích — xem 3.5)"],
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
        "hợp hết bộ nhớ GPU, early stopping sau 3 lần eval không cải thiện (theo ppl), lưu "
        "`checkpoint-last` và `checkpoint-best-rouge`. Hai tệp trọng số cuối cùng có cùng kích "
        "thước 1.226.836.091 byte (~1,17 GiB) cho Assembly và Python; liên kết Google Drive được "
        "ghi trong README để tái lập.")
    R.p("Khi đánh giá, checkpoint `checkpoint-best-rouge` được dùng để suy luận beam search trên "
        "tập test, sinh ra ba tệp: `test_hyp.csv` (mã canonical), `test_hyp_decanon.csv` (sau "
        "decanonicalize) và `test_ref.csv`; ngoài ra còn có dự đoán trên tập dev "
        "(`valid_hyp.csv`, `valid_ref.csv`). Nhóm lưu chúng trong `runs/<lang>/test_output/` kèm "
        "10 tệp CSV nguồn từ Google Drive; riêng log huấn luyện (loss theo epoch) không có trong "
        "kho mã nên báo cáo không đưa đường cong loss.")
    R.p("**Quy trình đánh giá RQ1.** `metrics_rq1.py` được tham số hóa để: (i) chạy lại các "
        "cột baseline từ `result/post_result/<lang>/<Model>_post.csv` (cùng tệp tham chiếu "
        "`data/{encoder,decoder}-test.out` sau khi làm sạch); (ii) đánh giá thêm một cột mới từ "
        "thư mục dự đoán ngoài bằng `--pred_dir`, `--pred_file`, `--label`, `--merge`. Khi chạy "
        "lại toàn bộ 7 mô hình gốc, kết quả trùng khớp từng chữ số với số liệu đã công bố trong "
        "`result/RQ1_metrics.csv`. Lệnh tái lập được đặt trong Phụ lục A.")

    # ------------------------------------------------------------------ 3.3
    R.h2("3.3. Kết quả RQ1")
    R.p("Bảng 3.3 và 3.4 trình bày kết quả trên hai ngôn ngữ theo cùng ba độ đo BLEU-4, ROUGE-W "
        "và EM. Bảy dòng đầu là số liệu của bài báo (tái tạo từ `post_result`); dòng cuối là mô "
        "hình do nhóm tự huấn luyện, đánh giá bằng mã nguồn trên tệp `test_hyp_decanon.csv`. "
        "Hình 3.1 minh họa trực quan cùng số liệu.")
    asm_rows = [
        ["Seq2Seq", "33,03", "56,24", "32,13"],
        ["Transformer", "69,74", "59,43", "38,03"],
        ["CodeBERT", "81,70", "67,35", "51,80"],
        ["CodeGPT", "46,64", "66,51", "48,20"],
        ["CodeGPT_Adapted", "22,67", "68,61", "61,31"],
        ["DualSC", "75,70", "64,70", "50,16"],
        ["ExploitGen (bài báo)", "91,65", "74,25", "66,89"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**85,96**", "**70,54**", "**55,08**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], asm_rows,
            "RQ1 — Assembly, N = 305 (7 dòng đầu từ bài báo; dòng cuối là mô hình tự huấn luyện).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    py_rows = [
        ["Seq2Seq", "15,93", "48,50", "27,47"],
        ["Transformer", "15,61", "49,88", "28,80"],
        ["CodeBERT", "18,24", "54,10", "34,93"],
        ["CodeGPT", "18,85", "52,77", "30,67"],
        ["CodeGPT_Adapted", "18,95", "54,08", "36,00"],
        ["DualSC", "18,17", "51,92", "33,60"],
        ["ExploitGen (bài báo)", "19,82", "55,93", "38,13"],
        ["**ExploitGen (nhóm tự huấn luyện)**", "**30,01**", "**60,53**", "**36,27**"],
    ]
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)"], py_rows,
            "RQ1 — Python, N = 375 (7 dòng đầu từ bài báo; dòng cuối là mô hình tự huấn luyện).",
            widths=[5.8, 3.1, 3.1, 3.1], font_size=10.3, bold_rows=(7,))
    R.figure("fig_rq1_metrics.png",
             "So sánh ba độ đo RQ1 giữa 7 mô hình của bài báo và ExploitGen nhóm tự huấn luyện.",
             width_cm=15.6)
    R.p("**Nhận xét về Assembly.** Mô hình do nhóm tự huấn luyện đạt 85,96 BLEU-4, 70,54 ROUGE-W "
        "và 55,08 EM, xếp thứ hai ở BLEU-4/ROUGE-W (chỉ sau ExploitGen của bài báo: 91,65 / "
        "74,25) nhưng xếp thứ ba ở EM, sau cả CodeGPT_Adapted (61,31). Nói cách khác, mô hình "
        "tự huấn luyện vượt toàn bộ 6 baseline ở BLEU-4/ROUGE-W nhưng **không** vượt "
        "CodeGPT_Adapted ở độ khớp tuyệt đối; nhồi thêm ngữ cảnh encoding không đồng nghĩa với "
        "tăng EM. Đây là điểm khác với kết luận sơ bộ trước đó của nhóm và đã được sửa lại trong "
        "kế hoạch và báo cáo này.")
    R.p("**Nhận xét về Python.** Mô hình tự huấn luyện đạt 30,01 BLEU-4, 60,53 ROUGE-W và 36,27 "
        "EM, đứng đầu cả BLEU-4 lẫn ROUGE-W (vượt cả ExploitGen gốc 19,82 / 55,93) và xếp thứ "
        "hai ở EM (sau 38,13 của ExploitGen gốc, trên CodeGPT_Adapted 36,00). Mức BLEU-4 tăng "
        "mạnh ~10 điểm so với bài báo một phần vì bước decanonicalize khôi phục đúng các chuỗi "
        "literal và tên biến có sẵn trong mô tả tự nhiên. Để kiểm tra nguy cơ rò rỉ dữ liệu, "
        "nhóm thống kê token do decanonicalize thêm vào: Assembly 938/938 (100%) và Python "
        "276/435 (63,4%) đều xuất hiện trong `raw_nl`; số token chỉ có ở mã tham chiếu nhưng "
        "không có trong mô tả là **0**. Do đó mức cải thiện phản ánh việc “khôi phục định danh” "
        "chứ không phải sao chép từ nhãn, tuy nhiên EM Python không tăng tương ứng (36,27%) cho "
        "thấy cấu trúc mã vẫn còn nhiều lỗi.")
    R.p("**Độ tin cậy của phép so sánh.** Hai cột khác nguồn gốc: 7 dòng đầu là đầu ra của các "
        "mô hình đã được tác giả đánh giá; dòng cuối do nhóm chạy suy luận bằng checkpoint tự "
        "huấn luyện trên cùng tập test. Bộ từ vựng, tiền xử lý và mã đánh giá giống nhau; nhóm "
        "không huấn luyện lại 6 baseline vì giới hạn ngân sách GPU. Hạn chế này được nêu ở "
        "Chương 6.")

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
    R.note("Lưu ý về EM Python:", "EM theo pipeline là 36,27% (khớp tuyệt đối sau `clean_code`), "
           "trong khi EM token là 55,20%. Nguyên nhân là `code_tokenize` 0.2.1 không tương thích "
           "`tree_sitter` 0.26.0 khiến `clean_code_python` rơi vào nhánh fallback (chỉ thay dấu "
           "nháy và giữ nguyên khoảng trắng); vì vậy 36,27% phạt cả khác biệt khoảng trắng. Bảng "
           "RQ1 vẫn dùng con số pipeline để nhất quán với các cột baseline; EM token được báo "
           "cáo song song để đánh giá đúng năng lực nội dung.")

    # ------------------------------------------------------------------ 3.5
    R.h2("3.5. Các phát hiện kỹ thuật khi tái lập")
    R.p("Quá trình tái lập phát hiện một số vấn đề trong mã nguồn và môi trường gốc. Bảng 3.7 "
        "tóm tắt nguyên nhân, cách xử lý và ảnh hưởng; các sửa đổi đều được commit vào kho mã.")
    R.table(["#", "Vấn đề phát hiện", "Cách xử lý của nhóm", "Ảnh hưởng / ghi chú"],
            [["1", "`model.py` mã hóa cứng `torch.cuda` ở 3 chỗ (tensor `zero` trong nhánh "
                   "predict, `Beam.tt = torch.cuda`, `torch.load` không có `map_location`), "
                   "nhưng PyTorch local chỉ có CPU.",
              "Chuyển sang `device` của encoder: tạo tensor `zero` theo `encoder_output.device`, "
              "truyền `device` vào `Beam`, `torch.load(..., map_location=self.device)`.",
              "Nhờ đó beam search và demo chạy được trên CPU; trước khi sửa, test/predict lỗi."],
             ["2", "`clean_code_python` (logic tokenizer) gọi code_tokenize 0.2.1 kèm tree_sitter "
                   "0.26.0 → `AttributeError: type object 'tree_sitter.Language' has no attribute "
                   "'build_library'`; hàm bắt Exception và fallback về chuỗi thô.",
              "Không hạ cấp tree_sitter (ảnh hưởng toàn bộ bộ dữ liệu gốc); ghi nhận fallback "
              "và báo cáo cả EM pipeline lẫn EM token.",
              "Python EM pipeline 36,27% vs EM token 55,20%; Colab cho cùng kết quả nên hai cột "
              "nhất quán."],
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
              "Ghi nhận là lỗi thiết kế chặn ablation; đề xuất thêm cờ `--no_attention`, "
              "`--no_fusion`, `--no_residual`, `--no_template` trong hướng phát triển.",
              "Là lý do trực tiếp khiến RQ2/RQ3 chưa thể chạy trong khuôn khổ đồ án."],
             ["6", "`demo_exploitgen.py` cũ mô phỏng slot map bằng regex/dict viết tay và in "
                   "kết luận Wilcoxon cứng (`p < 0.001`) khi thiếu scipy.",
              "Không dùng lại; `app.py` gọi `utils/OurCanonical.py` thật cho canonicalize/"
              "decanonicalize. Bảng Wilcoxon không hiển thị nếu chưa chạy kiểm định.",
              "Loại bỏ rủi ro trình bày số liệu chưa kiểm chứng trong demo."],
             ["7", "Môi trường bị chặn proxy khi tải dữ liệu NLTK; thiếu `wordnet`/`omw-1.4` "
                   "khiến `OurCanonical.stdz_intent` trả về slot rỗng.",
              "Chạy `nltk.downloader wordnet omw-1.4` với `NLTK_ALLOW_PROXIED_URLOPEN=1`; ghi "
              "hướng dẫn vào README; dữ liệu lưu tại `%APPDATA%\\nltk_data`.",
              "Canonicalization hoạt động đầy đủ trên mọi mẫu Python."]],
            "Các phát hiện kỹ thuật khi tái lập ExploitGen và cách xử lý của nhóm.",
            widths=[0.5, 4.7, 4.7, 4.6], font_size=9.2, header_size=9.5)

    # ------------------------------------------------------------------ 3.6
    R.h2("3.6. Phạm vi chưa thực hiện: RQ2 và RQ3")
    R.p("Nhóm quyết định **không tái hiện RQ2 và RQ3** trong khuôn khổ đồ án, vì các lý do "
        "sau được ghi nhận minh bạch:")
    R.bullets([
        "**RQ2 (ablation template augmentation)** đòi hỏi huấn luyện thêm các mô hình trên "
        "phiên bản dữ liệu không có template (mô tả thô `raw_nl` + mã thô `raw_code`) và một "
        "biến thể canonicalize nhưng không decanonicalize, kèm độ đo trích xuất slot. Hiện "
        "`train_exploitgen.py` chưa có cờ tạo dữ liệu này; ước tính thêm 4–6,5 giờ GPU cho hai "
        "ngôn ngữ.",
        "**RQ3 (ablation attention/residual)** cần 4 biến thể kiến trúc (Full, w/o Attention, "
        "w/o Residual, w/o Both) cho mỗi ngôn ngữ, tức 3 cấu hình mới × 2 ngôn ngữ ≈ 12–20 giờ "
        "GPU trên Colab/Kaggle, cộng script kiểm định Wilcoxon trên kết quả mới. Điểm chặn kỹ "
        "thuật lớn nhất là residual bị hard-code, muốn làm được phải sửa `model.py` và mở "
        "cờ trong script huấn luyện.",
        "**Giới hạn ngân sách/thời gian:** khi cộng với phần mở rộng TC4 (bộ CVE mới, LLM "
        "benchmark, validator, demo) chất lượng đồ án có thể tập trung hơn nếu ưu tiên RQ1 và "
        "các hướng mở rộng có giá trị trực tiếp; tuy nhiên báo cáo nêu rõ đây là **phạm vi chưa "
        "hoàn thành**, không phải kết quả đã làm.",
    ])
    R.p("Quy trình đề xuất nếu tiếp tục: (1) thêm cờ `--no_attention`, `--no_fusion`, "
        "`--no_residual`, `--no_template` vào `train_exploitgen.py`/`model.py`; (2) huấn luyện "
        "các biến thể với cùng siêu tham số và early-stopping (không giảm epoch để bảo đảm công "
        "bằng); (3) đánh giá bằng `metrics_rq1.py` với tham số `--label` cho từng biến thể và "
        "kiểm định Wilcoxon paired trên cùng danh sách mẫu; (4) viết báo cáo cập nhật bảng "
        "ablation và vẽ biểu đồ đóng góp thành phần.")
