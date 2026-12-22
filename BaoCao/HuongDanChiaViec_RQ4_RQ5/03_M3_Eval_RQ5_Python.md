# Hướng dẫn M3 — Pipeline đánh giá + train RQ5 Python (2 run)

> Nhóm NT521 — Nhóm 04. File này là hướng dẫn riêng cho **M3**.
> M3 phụ trách **pipeline đánh giá/Wilcoxon** cho RQ4–RQ5 và chạy **2 run RQ5 Python**: `SEM only`, `FUS only`.
>
> **CẬP NHẬT:** Pipeline đánh giá đã có sẵn trong `ExploitGen/ablation_rq4_rq5/`:
> `eval_ablation.py` (metrics + decanon, trừ `raw2raw`) và `wilcoxon_ablation.py`
> (Wilcoxon paired vs self, Holm riêng RQ4/RQ5). M3 chỉ cần pull commit, kiểm tra hồi quy
> self, train 2 run bằng `python ablation_rq4_rq5/train_ablation.py ...`, rồi chạy eval/Wilcoxon.
> Xem `ExploitGen/ablation_rq4_rq5/README.md`.

---

## 0. Thông tin chung

- Repo local: `D:\Study\NT521_LTAT\project\NT521_project`
- Thư mục chạy script: `ExploitGen/`
- Python local: từ `ExploitGen/` dùng `..\.venv\Scripts\python.exe`
- Colab: tài khoản riêng của M3, GPU **T4**.
- Reference đánh giá: cột `raw_code` trong `data/<lang>/test.csv`
- Test size: Python **375**, Assembly **305**.
- Không ghi đè:
  - `result/RQ1_metrics.csv/.md`
  - `runs/python/test_output/`
  - `runs/assembly/test_output/`

### Giá trị self cần kiểm tra lại bằng script đánh giá

| Ngôn ngữ | BLEU-4 | ROUGE-W | EM |
|---|---:|---:|---:|
| Assembly | 84,01 | 70,54 | 55,08 |
| Python | 82,06 | 70,69 | 54,67 |

Đây là **regression test** bắt buộc: pipeline mới phải tái tạo được các số này (sai số làm tròn rất nhỏ) trên output self hiện có.

---

## 1. Mục tiêu của M3

### Phần đánh giá
1. Viết/ mở rộng script chấm điểm cho các run ablation nằm ngoài `runs/<lang>/test_output`.
2. Chấm đủ 12 run RQ4/RQ5 khi đồng đội bàn giao:
   - RQ4: 6 run (3 Python + 3 Assembly)
   - RQ5: 6 run (3 Python + 3 Assembly)
3. Tạo bảng so sánh RQ4/RQ5.
4. Chạy Wilcoxon paired giữa biến thể và mô hình đầy đủ (self), có hiệu chỉnh Holm.

### Phần train
Chạy trên Colab của M3:
1. RQ5 Python `SEM only`
2. RQ5 Python `FUS only`

Ước tính: **6–10 giờ GPU** cho 2 run.

---

## 2. Việc đánh giá cần làm (chi tiết)

### 2.1. Vì sao phải viết script mới

Các script hiện tại đang mặc định đường dẫn:

- `decanonicalize_batch.py` đọc cố định `runs/<lang>/test_output/test_hyp.csv`.
- `metrics_rq1.py` có `--pred_dir`, `--pred_file`, `--label`, `--clean_pred`, `--merge`, `--out` nhưng chưa có bước tự decanonicalize.
- `wilcoxon_rq1.py` hiện chỉ so ExploitGen với 3 baseline cố định (RQ1), chưa so các biến thể ablation.

Vì vậy M3 nên tạo **script wrapper riêng** (ví dụ `eval_ablation.py`) hoặc mở rộng script hiện có nhưng không làm hỏng pipeline RQ1.

### 2.2. Quy trình chấm một run

Với một run `<run_dir>`, ngôn ngữ `lang`, loại output:

1. Đọc dự đoán:
   - `<run_dir>/test_output/test_hyp.csv`
   - Kiểm tra số dòng = 375 (Python) hoặc 305 (Assembly).

2. Xử lý theo biến thể:
   - **`raw2raw`**: dự đoán là `raw_code` → **không decanonicalize**; chỉ cần `clean_code` khi chấm.
   - **`raw2temp`, `temp2temp`, `dual2temp` và mọi biến thể RQ5**:
     - Dự đoán là `temp_code` → cần decanonicalize.
     - Dùng `raw_nl` từ `data/<lang>/test.csv` và dự đoán `test_hyp.csv`.
     - Dùng đúng logic của `decanonicalize_batch.py`:
       - Python: `utils.python.get_decanonical_snippet(clean_nl(raw_nl), pred)`
       - Assembly: `utils.assembly.get_decanonical_snippet(clean_nl(raw_nl), pred.replace('"', ''))`
     - Ghi file `test_hyp_decanon.csv` cạnh `test_hyp.csv`.

3. Chấm điểm:
   - Có thể gọi `metrics_rq1.py` với:
     - `--langs <lang>`
     - `--pred_dir <run_dir>/test_output`
     - `--pred_file test_hyp_decanon.csv` (hoặc `test_hyp.csv` với `raw2raw`)
     - `--clean_pred`
     - `--label "<tên biến thể>"` (tên duy nhất, rõ RQ4/RQ5 + ngôn ngữ + biến thể)
     - `--out result/rq4_ablation` hoặc `result/rq5_ablation`
     - `--merge`
   - Hoặc gọi trực tiếp các hàm trong `metrics_rq1.py` và ghi CSV/ MD theo format của nhóm.

4. Không ghi đè `result/RQ1_metrics.*`; mọi kết quả ablation ghi vào:
   - `result/rq4_ablation.csv/.md`
   - `result/rq5_ablation.csv/.md`

### 2.3. Tên gọi đề xuất

**RQ4:**
- `RQ4 Python Raw->Raw`
- `RQ4 Python Raw->Temp`
- `RQ4 Python Temp->Temp`
- `RQ4 Assembly Raw->Raw`
- `RQ4 Assembly Raw->Temp`
- `RQ4 Assembly Temp->Temp`
- So sánh với `ExploitGen (self) / Dual->Temp`

**RQ5:**
- `RQ5 Python No SEM/FUS`
- `RQ5 Python SEM only`
- `RQ5 Python FUS only`
- `RQ5 Assembly No SEM/FUS`
- `RQ5 Assembly SEM only`
- `RQ5 Assembly FUS only`
- So sánh với `ExploitGen (self) / SEM+FUS`

### 2.4. Kiểm tra hồi quy pipeline

Trước khi chấm ablation, chạy pipeline trên output self hiện có:

- `runs/python/test_output/test_hyp_decanon.csv`
- `runs/assembly/test_output/test_hyp_decanon.csv`

Xác nhận cho ra đúng gần đúng:
- Python: 82,06 / 70,69 / 54,67
- Assembly: 84,01 / 70,54 / 55,08

Nếu lệch nhiều, dừng lại kiểm tra:
- reference có đúng `data/<lang>/test.csv` cột `raw_code` không;
- có áp dụng `clean_pred` không;
- BLEU-4 có dùng `sentence_bleu` theo câu, smoothing method1 không;
- thứ tự dòng có khớp không.

### 2.5. Wilcoxon cho ablation

Tạo script `wilcoxon_ablation.py` (hoặc mở rộng tương tự `wilcoxon_rq1.py`) với yêu cầu:

- Đơn vị paired: từng mẫu test.
- So sánh:
  - **RQ4**: self `Dual → Temp` vs từng biến thể `Raw→Raw`, `Raw→Temp`, `Temp→Temp`.
  - **RQ5**: self `SEM+FUS` vs từng biến thể `No SEM/FUS`, `SEM only`, `FUS only`.
- Mỗi so sánh trên 3 độ đo (BLEU-4, ROUGE-W, EM) × 2 ngôn ngữ.
- Tổng mỗi RQ: **18 kiểm định**.
- Phương pháp:
  - `scipy.stats.wilcoxon` hai phía (`alternative="two-sided"`, `zero_method="wilcox"`).
  - Hiệu chỉnh Holm–Bonferroni **riêng cho 18 kiểm định của mỗi RQ**.
  - Mức ý nghĩa 0,05.
- Xuất:
  - `result/rq4_wilcoxon.csv/.md`
  - `result/rq5_wilcoxon.csv/.md`
- Cột cần có:
  - Language, Variant, Baseline/Full, Metric, N, Mean_Variant, Mean_Full, Mean_Diff, Wins/Ties/Losses, p_value, p_holm, Significant_0.05.
- Lưu ý: nếu p_holm > 0,05 thì kết luận **không có bằng chứng khác biệt**, không nói “kém hơn” chắc chắn.

---

## 3. Train trên Colab của M3

### 3.1. Chuẩn bị

- Theo `train_exploitgen_colab.ipynb`: T4 GPU, clone/pull repo, cài thư viện, tải `codebert-base`.
- Mount Drive riêng của M3:
  - `MyDrive/NT521_ExploitGen/rq5/`

### 3.2. Chờ code RQ5 từ M2

M3 chỉ chạy sau khi M2 đã merge code và báo smoke test OK. Kiểm tra `python ablation_rq4_rq5/train_ablation.py --help` có các cờ:

```text
--no_attention
--no_fusion
--no_residual
--no_l2_norm
```

### 3.3. Run 1 — RQ5 Python `SEM only`

Theo Table 8:
- Bật Semantic Attention: không truyền `--no_attention`
- Tắt Fusion: truyền `--no_fusion`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --no_fusion \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/python_semonly \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

### 3.4. Run 2 — RQ5 Python `FUS only`

- Tắt Semantic Attention: `--no_attention`
- Fusion bật: không truyền `--no_fusion`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --no_attention \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/python_fusonly \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

Kiểm tra:
- Mỗi run có `test_hyp.csv` đúng **375** dòng.
- Không dùng `--no_test`.
- Có `config.json`, `RUN.md`, log, `checkpoint-best-rouge`.
- Ghi lại thời gian thực tế chạy trên T4.

### 3.5. `RUN.md` mẫu

```markdown
# Run: rq5_python_semonly
- Người chạy: M3
- Ngày/giờ:
- Commit code:
- Lệnh chạy:
- Thời gian train:
- Epoch dừng:
- Best dev ROUGE-W:
- Đường dẫn checkpoint:
- Đường dẫn test_output:
- Ghi chú/lỗi:
```

---

## 4. Thu thập kết quả từ đồng đội

M3 cần nhận:

- Từ M1:
  - `rq4/python_raw2raw`
  - `rq4/python_raw2temp`
- Từ M2:
  - `rq4/assembly_raw2raw`
  - `rq4/assembly_raw2temp`
  - `rq4/assembly_temp2temp`
  - `rq4/python_temp2temp`
- Từ M4:
  - `rq5/assembly_nosemnofus`
  - `rq5/assembly_semonly`
  - `rq5/assembly_fusonly`
  - `rq5/python_nosemnofus`
- Của M3:
  - `rq5/python_semonly`
  - `rq5/python_fusonly`

Với mỗi run, chỉ cần nhận:
- `test_output/test_hyp.csv`
- `config.json`
- `RUN.md`/log
- Không cần tải toàn bộ checkpoint 1,17 GB nếu không phải chạy lại test.

---

## 5. Bàn giao cho M4

Gửi M4:
1. `result/rq4_ablation.csv/.md`
2. `result/rq5_ablation.csv/.md`
3. `result/rq4_wilcoxon.csv/.md`
4. `result/rq5_wilcoxon.csv/.md`
5. Bản tóm tắt 5–10 dòng:
   - Biến thể nào cao/thấp nhất mỗi ngôn ngữ;
   - Biến thể nào khác self có ý nghĩa sau Holm;
   - Cảnh báo hạn chế (1 seed, test nhỏ, khác base so với paper).
6. Ghi chú kỹ thuật về cách decanonicalize và trường hợp `raw2raw`.

---

## 6. Checklist hoàn thành của M3

- [ ] Wrapper chấm điểm chấp nhận `<run_dir>` tùy ý.
- [ ] Phân biệt đúng `raw2raw` (không decanon) và các biến thể output `temp_code`.
- [ ] Kiểm tra hồi quy tái tạo đúng metrics self.
- [ ] Ghi kết quả vào `result/rq4_ablation.*`, `result/rq5_ablation.*`, không ghi đè RQ1.
- [ ] Train xong RQ5 Python `SEM only`.
- [ ] Train xong RQ5 Python `FUS only`.
- [ ] Chấm đủ 12 run.
- [ ] Chạy Wilcoxon ablation với Holm cho cả RQ4 và RQ5.
- [ ] Bàn giao bảng + tóm tắt cho M4.
