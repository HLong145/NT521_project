# Hướng dẫn M4 — Kiểm tra baseline/report + train RQ5 Assembly (3 run) + RQ5 Python No SEM/FUS

> Nhóm NT521 — Nhóm 04. File này là hướng dẫn riêng cho **M4**.
> M4 phụ trách **kiểm tra số liệu nền, tổng hợp báo cáo/slide**, và chạy **4 run RQ5**: 3 biến thể Assembly + Python `No SEM/FUS`.
>
> **CẬP NHẬT:** Code RQ4/RQ5 đã có sẵn trong `ExploitGen/ablation_rq4_rq5/` (không sửa code gốc).
> M4 train bằng `python ablation_rq4_rq5/train_ablation.py ...`; kết quả chấm bằng
> `eval_ablation.py` + `wilcoxon_ablation.py`. Xem `ExploitGen/ablation_rq4_rq5/README.md`.

---

## 0. Thông tin chung

- Repo local: `D:\Study\NT521_LTAT\project\NT521_project`
- Thư mục chạy script: `ExploitGen/`
- Python local: từ `ExploitGen/` dùng `..\.venv\Scripts\python.exe`
- Colab: tài khoản riêng của M4, GPU **T4**.
- Test size: Python **375**, Assembly **305**.
- Không ghi đè:
  - `runs/python/checkpoint-best-rouge/`
  - `runs/assembly/checkpoint-best-rouge/`
  - `result/RQ1_metrics.*`

### Số liệu self hiện có để đối chiếu

| Ngôn ngữ | BLEU-4 | ROUGE-W | EM |
|---|---:|---:|---:|
| Assembly (N=305) | 84,01 | 70,54 | 55,08 |
| Python (N=375) | 82,06 | 70,69 | 54,67 |

---

## 1. Mục tiêu của M4

### Trước khi train: kiểm tra nền
1. Xác nhận môi trường đánh giá local/CPU hoạt động đúng.
2. Kiểm tra lại output self hiện có và các con số nền ở trên.
3. Chuẩn bị thư mục Drive chung, mẫu `RUN.md`, bảng trống RQ4/RQ5.
4. Nghiên cứu trước cách trình bày RQ4/RQ5 trong báo cáo/slide.

### Phần train
Trên tài khoản Colab của M4:
1. RQ5 Assembly `No SEM/FUS`
2. RQ5 Assembly `SEM only`
3. RQ5 Assembly `FUS only`
4. RQ5 Python `No SEM/FUS`

Ước tính: **6–9,5 giờ GPU** (3 run Assembly khoảng 3–4,5 giờ; run Python khoảng 3–5 giờ).

### Sau khi train: tổng hợp
- Nhận bảng metrics/Wilcoxon từ M3.
- Kiểm tra tính hợp lý, đối chiếu với mô hình self.
- Viết phần RQ4/RQ5 vào báo cáo, cập nhật slide/kịch bản nếu nhóm yêu cầu.

---

## 2. Việc cần làm trước khi train

### 2.1. Kiểm tra môi trường local

Từ `ExploitGen/`, chạy thử:

```powershell
..\.venv\Scripts\python.exe -c "import torch, transformers, nltk, pandas; print(torch.__version__, transformers.__version__)"
```

- Kiểm tra có `tree-sitter` đúng phiên bản nhóm đã pin (theo README/`setup_tokenizer.py`).
- Kiểm tra các file baseline self tồn tại:
  - `runs/python/test_output/test_hyp_decanon.csv`
  - `runs/assembly/test_output/test_hyp_decanon.csv`
- Chạy lại pipeline đánh giá self (phối hợp M3) để xác nhận:
  - Assembly: 84,01 / 70,54 / 55,08
  - Python: 82,06 / 70,69 / 54,67

Nếu thiếu file/cột, ghi lại để báo nhóm; không tự sửa số liệu.

### 2.2. Chuẩn bị cấu trúc lưu kết quả

Tạo thư mục Drive riêng của M4:

```text
MyDrive/NT521_ExploitGen/rq5/
  assembly_nosemnofus/
  assembly_semonly/
  assembly_fusonly/
  python_nosemnofus/
```

Mỗi thư mục run cần lưu:
- `config.json`
- `RUN.md`
- `test_output/test_hyp.csv`
- `test_output/test_ref.csv`
- `checkpoint-best-rouge/pytorch_model.bin`
- log terminal

Ngoài ra M4 nên tạo bảng theo dõi chung (có thể để trong Drive hoặc file markdown trao đổi nội bộ) với các cột:
- Run, Người chạy, Trạng thái, Thời gian, Best dev ROUGE-W, Đường dẫn test_hyp, Ghi chú.

### 2.3. Chuẩn bị nội dung báo cáo (làm song song khi chờ code)

Soạn khung mục RQ4/RQ5 theo đúng văn phong nhóm:
- **RQ4 hỏi gì:** ảnh hưởng của định dạng đầu vào (`Raw→Raw`, `Raw→Temp`, `Temp→Temp`, `Dual→Temp`).
- **RQ5 hỏi gì:** đóng góp của Semantic Attention (SEM) và Fusion (FUS).
- **Cách đánh giá:** cùng test set, cùng protocol metric `raw_code` sau decanonicalize/clean.
- **Bảng dự kiến:** theo Table 7 và Table 8 của paper (chỉ để đối chiếu, không copy số của paper làm số của nhóm).
- **Lưu ý trung thực:**
  - Kết quả của nhóm dùng `microsoft/codebert-base`, không phải FG-CodeBERT của paper.
  - Siêu tham số nhóm: `lr=5e-5`, `batch_size=16` (paper: `4e-5`, `32`).
  - Mỗi biến thể mới chạy 1 seed; so sánh là trong điều kiện của nhóm.
  - Không suy diễn quá mức từ BLEU/ROUGE/EM sang tính đúng ngữ nghĩa.

---

## 3. Train trên Colab của M4

### 3.1. Chuẩn bị Colab

Theo `train_exploitgen_colab.ipynb`:
- Runtime type: **T4 GPU**.
- Clone/pull repo nhóm.
- Cài thư viện, tải `codebert-base`.
- Mount Drive riêng của M4 theo cấu trúc ở mục 2.2.

### 3.2. Chờ code RQ5 từ M2

M4 chỉ chạy sau khi M2 merge code và xác nhận smoke test 4 tổ hợp OK.
Kiểm tra `--help` có các cờ:

```text
--no_attention
--no_fusion
--no_residual
--no_l2_norm
```

### 3.3. Ba run RQ5 Assembly

#### Run 1 — `No SEM/FUS`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --no_attention \
  --no_fusion \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/assembly_nosemnofus \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

#### Run 2 — `SEM only`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --no_fusion \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/assembly_semonly \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

#### Run 3 — `FUS only`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --no_attention \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/assembly_fusonly \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

### 3.4. Run 4 — RQ5 Python `No SEM/FUS`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --no_attention \
  --no_fusion \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq5/python_nosemnofus \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

Kiểm tra:
- Assembly: `test_hyp.csv` đúng **305** dòng.
- Python: đúng **375** dòng.
- Không dùng `--no_test`.
- Có `config.json`, `RUN.md`, log.

### 3.5. `RUN.md` mẫu

```markdown
# Run: rq5_assembly_nosemnofus
- Người chạy: M4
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

### 3.6. Thứ tự chạy gợi ý

- Chạy 1 run Assembly trước để xác nhận code RQ5 hoạt động tốt và đo thời gian thực tế.
- Nếu ổn, chạy run Python dài trước hoặc chạy nốt 2 run Assembly tùy phiên Colab.
- Luôn lưu checkpoint + `test_hyp.csv` lên Drive ngay sau khi run xong.

---

## 4. Bàn giao và tổng hợp sau train

### 4.1. Gửi M3 để chấm điểm

Gửi M3:
- `rq5/assembly_nosemnofus/test_output/test_hyp.csv`
- `rq5/assembly_semonly/test_output/test_hyp.csv`
- `rq5/assembly_fusonly/test_output/test_hyp.csv`
- `rq5/python_nosemnofus/test_output/test_hyp.csv`
- Các `config.json`, `RUN.md` tương ứng.

Không cần gửi checkpoint 1,17 GB nếu M3 chỉ chấm từ file dự đoán; giữ checkpoint trên Drive để dự phòng.

### 4.2. Nhận kết quả từ M3

Nhận:
- `result/rq4_ablation.csv/.md`
- `result/rq5_ablation.csv/.md`
- `result/rq4_wilcoxon.csv/.md`
- `result/rq5_wilcoxon.csv/.md`

### 4.3. Kiểm tra tính hợp lý

Trước khi viết báo cáo, kiểm tra:
- Đủ 6 dòng RQ4 (3 biến thể × 2 ngôn ngữ) so với self.
- Đủ 6 dòng RQ5 (3 biến thể × 2 ngôn ngữ) so với self.
- Không có N sai (375/305), không có dòng trùng.
- Không có kết luận “có ý nghĩa” nếu `p_holm >= 0,05`.
- Delta so với self được tính đúng chiều (variant − self hoặc ghi rõ chiều).

### 4.4. Viết báo cáo/slide

M4 chủ trì bản nháp, có thể phối hợp M1/M2/M3 kiểm tra:
- Mô tả RQ4/RQ5, bảng kết quả, nhận xét theo trung thực.
- Nêu rõ khác biệt so với paper (base, siêu tham số, 1 seed, số liệu nhóm tự đo).
- Không khẳng định “tái lập chính xác Table 7/8” nếu số liệu không khớp; nên nói “kết quả ablation trong điều kiện tái lập của nhóm”.
- Nếu cập nhật báo cáo/slide, chỉ thực hiện khi nhóm đã thống nhất và giữ nguyên các phần đã có kết quả, tránh ghi đè nội dung cũ khi chưa kiểm tra.

---

## 5. Checklist hoàn thành của M4

- [ ] Đã kiểm tra môi trường local và output self.
- [ ] Đã xác nhận số liệu self: Assembly 84,01/70,54/55,08; Python 82,06/70,69/54,67.
- [ ] Đã tạo cấu trúc thư mục Drive và mẫu `RUN.md`.
- [ ] Đã soạn khung báo cáo RQ4/RQ5.
- [ ] Train xong 3 run RQ5 Assembly.
- [ ] Train xong RQ5 Python `No SEM/FUS`.
- [ ] Mỗi run có `config.json`, `RUN.md`, test output đúng số dòng.
- [ ] Đã gửi M3 file dự đoán để chấm.
- [ ] Đã nhận bảng metrics + Wilcoxon và kiểm tra hợp lý.
- [ ] Đã hoàn thành bản nháp báo cáo/slide RQ4–RQ5.
