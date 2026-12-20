# Danh sách những việc cần sửa — NT521 ExploitGen

> Ngày rà soát: 2026-12-20
> Phạm vi: kiểm tra sau khi pull các commit báo cáo/slide, `app.py`, `validator.py`, bộ CVE mới và LLM benchmark.

## 0. Đánh giá nhanh

Đã cải thiện nhiều: có báo cáo/slide, demo Streamlit dùng `OurCanonical` thật, validator, bộ 30 CVE 2024–2026, LLM benchmark, sửa inference CPU và đã commit output trong `ExploitGen/runs/`.

Tuy nhiên **chưa ổn để nộp** vì:
1. RQ1 Python vẫn sai số so với bài báo, nhưng báo cáo/slide đang gắn nhãn là “số liệu bài báo”.
2. Số liệu `ExploitGen (self)` đang so lệch chuẩn do tokenizer fallback và decanonicalize chưa tokenize lại.
3. Báo cáo/slide/Q&A còn kết luận sai theo số liệu lỗi.
4. Còn lỗi nhỏ trong script và một số việc dọn repo trước khi nộp.

---

## 1. Việc ưu tiên cao nhất — sửa RQ1 và số liệu bài báo

### 1.1. RQ1 Python đang sai hoàn toàn

File đang sai:
- `ExploitGen/result/RQ1_metrics.csv`
- `ExploitGen/result/RQ1_metrics.md`
- `BaoCao/report_part2.py`
- `BaoCao/build_figures.py`, `BaoCao/build_figures_v2.py`
- `BaoCao/build_slides.py`, `BaoCao/build_slides_v2.py`
- `BaoCao/NT521_Nhom04_BaoCao.docx`, `.pdf`, `NT521_Nhom04_Slide.pptx/.pdf`
- `BaoCao/KichBan_ThuyetTrinh_QA.md`

Hiện bảng đang ghi Python:

| Model | BLEU-4 | ROUGE-W | EM |
|---|---:|---:|---:|
| ExploitGen (đang ghi) | 19.82 | 55.93 | 38.13 |
| ExploitGen — paper Table 4 | **91.27** | **75.68** | **70.93** |

Toàn bộ 7 dòng Python đều lệch lớn. Bên Assembly, ROUGE-W/EM gần khớp paper nhưng BLEU cũng lệch (ví dụ ExploitGen 91.65 thay vì 88.70; Seq2Seq 33.03 thay vì 64.67).

**Nguyên nhân:**
- `ExploitGen/metrics_rq1.py` → `clean_code_python()` bắt mọi `Exception` rồi trả lại chuỗi gốc.
- `requirements.lock.txt` pin `tree-sitter==0.26.0` không tương thích `code_tokenize==0.2.1` → tokenize Python thất bại âm thầm, reference chưa được tách token trong khi prediction đã có khoảng trắng.

**Số ROUGE-W / EM đúng khi dùng reference `ExploitGen/data/python/test.csv` cột `raw_code`:**

| Model | ROUGE-W | EM | Paper ROUGE-W / EM |
|---|---:|---:|---:|
| Seq2Seq | 60.13 | 37.33 | 60.18 / 37.33 |
| Transformer | 63.11 | 41.07 | 63.21 / 41.07 |
| CodeBERT | 72.79 | 59.47 | 72.73 / 59.47 |
| CodeGPT | 67.19 | 48.80 | 67.10 / 48.80 |
| CodeGPT_Adapted | 71.52 | 62.67 | 71.40 / 62.67 |
| DualSC | 67.16 | 53.87 | 67.17 / 53.87 |
| ExploitGen | **75.68** | **70.93** | **75.68 / 70.93** |

**Về BLEU-4 (đã xử lý):** implementation `nltk.corpus_bleu` smoothing method4 ban đầu không cho ra số giống paper (ExploitGen Python 78.44 thay vì 91.27). Nhóm đã chuyển sang protocol tái lập được của Paper Table 4: trung bình `nltk.sentence_bleu` theo từng câu trên chuỗi ký tự, smoothing method1. Kết quả khớp Table 4 ở mức làm tròn (BLEU lệch ≤ 0,07 điểm ở 12/14 dòng; riêng CodeGPT lệch 4,97 điểm ở Assembly và 0,63 điểm ở Python), và `wilcoxon_rq1.py` dùng cùng protocol nên p-value cả ba độ đo đối chiếu trực tiếp được với Table 6.
- Cột BLEU-4 ghi rõ protocol trong `result/RQ1_metrics.md` và báo cáo/slide.
- Có bảng đối chiếu Paper Table 4 vs nhóm tính lại để minh bạch.

**Cần làm:**
- [x] Sửa `metrics_rq1.py`: bỏ fallback âm thầm; đọc reference từ `data/<lang>/test.csv` cột `raw_code` (đã sạch/tokenize sẵn), hoặc pin bộ `tree-sitter` + `code_tokenize` chạy thật sự và kiểm tra không raise.
- [x] Chạy lại `metrics_rq1.py` và cập nhật `result/RQ1_metrics.csv/.md`.
- [x] Sửa lỗi `NameError`: trong `eval_one()` có `print(f"  [!] {lang}/{model}: ...")` nhưng `model` không tồn tại → đổi thành `pred_file` hoặc truyền `model` vào hàm.
- [x] Cập nhật `build_figures*.py`, `build_report.py`, `build_slides*.py` rồi sinh lại DOCX/PDF/PPTX.
- [x] Sửa câu trong báo cáo kiểu “metrics_rq1.py chạy lại cho kết quả trùng khớp từng chỉ số với số liệu công bố” — không đúng với Python và BLEU.
- [x] Sửa nhãn “7 dòng đầu là số liệu của bài báo” → thực tế là `post_result` gốc của tác giả, được nhóm tính lại; ROUGE-W/EM khớp gần paper, còn BLEU-4 sau đó đã chuyển sang protocol Table 4 (sentence_bleu cấp câu, method1) nên cả ba độ đo khớp Table 4 ở mức làm tròn.

### 1.2. Kết luận/Q&A đang dựa trên số sai

- `KichBan_ThuyetTrinh_QA.md` Q1 đang nói self Python 30.01 BLEU vượt ExploitGen gốc 19.82 → **phải viết lại** sau khi sửa RQ1; thực tế ExploitGen gốc ~75.68 ROUGE-W / 70.93 EM, self hiện thấp hơn nhiều.
- Báo cáo/slide đang kết luận Python self “dẫn đầu BLEU-4 & ROUGE-W, vượt paper” → sẽ lật ngược sau khi tính đúng.
- Các câu hỏi Q4, Q15 trong kịch bản Q&A cũng cần rà lại theo số liệu mới.

---

## 2. Việc ưu tiên cao — đánh giá `ExploitGen (self)` và pipeline decanonicalize

### 2.1. Số self đang so lệch chuẩn

Hiện `RQ1_metrics` ghi Python self: **30.01 / 60.53 / 36.27** (BLEU-4 / ROUGE-W / EM).

Vấn đề:
- `ExploitGen/runs/python/test_output/test_hyp_decanon.csv` là code Python tự nhiên, chưa có khoảng trắng tokenize (ví dụ `bad_chars = hex('\x').decode('\x')`).
- Reference và pipeline chính thức `utils/python.py::ip_to_code_file` phải đưa prediction qua `clean_code()` → dạng token cách khoảng trắng giống `data/*/test.csv` cột `raw_code`.
- Do `clean_code_python` fallback, hai bên “cùng kiểu chưa tokenize” được so với nhau → điểm bị thổi phồng.
- Khi so `test_hyp_decanon.csv` với đúng reference `data/python/test.csv` (`raw_code`), điểm chỉ còn khoảng **10.5 BLEU / 46.6 ROUGE-W / 25.1 EM** (so trực tiếp, chưa qua `clean_code` do tokenizer lỗi).
- Tương tự trên 50 mẫu `python_test50`: self đang ghi 24.49/56.31/24.0 theo fallback; so với `raw_code` sạch chỉ còn 7.09/44.58/18.0.
- Trong repo không có script sinh `test_hyp_decanon.csv` (model.py chỉ ghi `test_hyp.csv` và `test_ref.csv`), nên chưa thể tái lập đầy đủ.

**Cần làm:**
- [x] Sửa tokenizer/`clean_code_python` trước.
- [x] Đánh giá lại `ExploitGen (self)` bằng đúng pipeline chính thức (`get_decanonical_snippet` → `clean_code` → so với `clean_code(raw ref)` hoặc `test.csv` `raw_code`).
- [x] Thêm script/CLI batch decanonicalize từ `test_hyp.csv` → `test_hyp_decanon.csv` để tái lập được.
- [x] Cập nhật lại bảng self trong `RQ1_metrics`, `error_analysis.md`, `llm_benchmark` (50 mẫu) và báo cáo/slide.
- [x] Ghi rõ lý do self thấp hơn paper: dùng `microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT, không có two-stage training, hyperparam lr/batch khác paper.

### 2.2. Lỗi thứ tự tham số trong `model.py`

- `ExploitGen/model.py` dòng 504 và 575:
  ```python
  metrics_dict = evaluate_list(csv_ref_list, csv_hyp_list)
  ```
- `utils/eval.py` định nghĩa `evaluate_list(prediction, ground_truth)`.
- Cần đổi thành:
  ```python
  metrics_dict = evaluate_list(csv_hyp_list, csv_ref_list)
  ```
- Ảnh hưởng: chọn `checkpoint-best-rouge` theo dev ROUGE-W bị tính ngược chiều và log dev metric không đúng.

---

## 3. Báo cáo / slide cần rà lại

- [x] `BaoCao/report_part2.py`: sửa bảng RQ1 (Python + BLEU), sửa nhận xét về self, bỏ tuyên bố “trùng khớp từng chỉ số”.
- [x] `BaoCao/report_part4.py`: sửa câu “metrics_rq1.py chạy lại cho kết quả trùng khớp số liệu công bố” và kết luận Python self dẫn đầu.
- [x] `BaoCao/build_slides.py`, `build_slides_v2.py`: sửa bảng Python và các bullet “self #1 BLEU/ROUGE, vượt paper”.
- [x] `BaoCao/build_figures.py`, `build_figures_v2.py`: cập nhật số liệu Python và self.
- [x] `BaoCao/KichBan_ThuyetTrinh_QA.md`: sửa Q1, Q4, Q15 theo số liệu mới; thống nhất câu chuyện “self thấp hơn paper do thiếu FG-CodeBERT/APT/TST” thay vì “self vượt paper”.
- [x] Sinh lại DOCX/PDF/PPTX sau khi sửa.
- [x] Giữ minh bạch phần RQ2–RQ6 chưa tái hiện trọn vẹn (bài báo có 6 RQ); nếu bị hỏi, giải thích rõ lý do và phạm vi đã làm (RQ1 + CVE mới + LLM benchmark + validator).

---

## 4. Các lỗi khác cần sửa

### 4.1. `ExploitGen/eval_cve_new.py`
- [x] Khi chạy lại **không có `--run_model`**, cuối file ghi đè `result/cve_new_analysis.json` với `model_metrics = None`, làm mất kết quả zero-shot đã lưu. Cần giữ lại `model_metrics` cũ nếu không chạy lại model.

### 4.2. `ExploitGen/app.py`
- [x] `canonicalize_nl()` đang bắt mọi exception rồi fallback sang `intent` gốc + `slot_map = {}`. Nếu thiếu NLTK wordnet/omw thì demo âm thầm sai; nên hiển thị cảnh báo rõ.

### 4.3. `ExploitGen/demo_exploitgen.py`
- [x] File cũ vẫn còn tracked, vẫn mô phỏng slot map bằng dict `<ip_0>` và hardcode p-value Wilcoxon. Dù Q&A nói không dùng, thầy có thể mở file này. Nên xoá hoặc đổi tên thành `demo_legacy_*.py` và ghi rõ trong README là không sử dụng.

### 4.4. `ExploitGen/train_exploitgen.py`
- [x] Default hiện là `lr=5e-5`, `batch_size=16`; paper dùng `4e-5`, batch 32. Báo cáo có nêu nhưng nên ghi rõ đây là khác biệt khi tái lập.

### 4.5. LLM benchmark
- [x] Các số đã lưu trong `result/llm_bench/*.json` nhìn chung tái lập được từ JSONL (Python-50: 38.82/68.69/56.0; CVE: 0.05/3.33/0.0; syntax-valid 40/50 và 23/30).
- [x] Tuy nhiên `llm_benchmark.py` cũng dùng `clean_code_python` đang lỗi fallback; sau khi sửa tokenizer cần chạy lại `--score` và cập nhật JSON/báo cáo.
- [x] `python_test50_exploitgen_self.json` không có script/lệnh tái lập trong repo; nên thêm script hoặc ghi rõ cách tính trong README.

---

## 5. Dọn repo trước khi nộp

- [x] **Khôi phục 3 file PoC đang bị xoá trong working tree** (`git status` báo `D`):
  - `ExploitGen/data/cve_new/poc/CVE-2025-50455_52667.py`
  - `ExploitGen/data/cve_new/poc/CVE-2026-67206_52672.py`
  - `ExploitGen/data/cve_new/poc/CVE-2026-87902_52690.py`
  - Chạy `git checkout -- ExploitGen/data/cve_new/poc/...` để restore (hoặc nếu cố ý xoá thì cập nhật CSV/stats/README cho khớp).
- [x] **6 file zip ~6.27 GB ở root chưa được ignore**:
  - `assembly-20261220T083605Z-1-00{1,2,3}.zip`
  - `python-20261220T083605Z-1-00{1,2,3}.zip`
  - Thêm `*.zip` vào `.gitignore` và chuyển zip ra ngoài thư mục nộp.
- [x] Kiểm tra link Google Drive trong README bằng tab ẩn danh (link hiện có `/u/1/`, dễ chỉ mở được khi đăng nhập đúng tài khoản).
- [x] Kiểm tra lại `requirements.lock.txt`: đang pin `tree-sitter==0.26.0` nhưng `code_tokenize==0.2.1` không tương thích; cần sửa lock hoặc bỏ phụ thuộc `code_tokenize` trong evaluation.

---

## 6. Checklist thứ tự thực hiện

- [x] 1. Sửa `metrics_rq1.py` + reference (`test.csv` `raw_code` hoặc tokenizer tương thích); chạy lại RQ1.
- [x] 2. Sửa `model.py` thứ tự `evaluate_list`; thêm script batch decanonicalize; đánh giá lại self bằng pipeline đúng.
- [x] 3. Cập nhật `RQ1_metrics.csv/.md`, `error_analysis.md`, `llm_bench/*.json`.
- [x] 4. Sửa báo cáo/slide/kịch bản Q&A và sinh lại DOCX/PDF/PPTX.
- [x] 5. Sửa `eval_cve_new.py`, cảnh báo `app.py`, xử lý `demo_exploitgen.py`.
- [x] 6. Dọn zip, khôi phục 3 PoC, kiểm tra `.gitignore` và link Drive.
- [x] 7. Chạy lại toàn bộ smoke test / `validator --batch` / `metrics_rq1.py` lần cuối trước khi nộp.

---

## 7. Điểm đã kiểm tra và đang ổn

- `validator.py --batch` cho Python: **288/375 = 76.8%** đúng như README/báo cáo.
- `validator.py --batch` cho Assembly: **171/305 = 56.07%** đúng như README/báo cáo (nasm có sẵn).
- Bộ dữ liệu CVE mới: 30 mẫu, metadata/stats khớp; các file `result/cve_new_analysis.*`, `result/llm_bench/*` đã có bằng chứng JSONL/JSON.
- `metrics_rq1.py` đã có tham số `--pred_dir`, `--pred_file`, `--label`, `--merge` để đánh giá model ngoài `post_result`.
