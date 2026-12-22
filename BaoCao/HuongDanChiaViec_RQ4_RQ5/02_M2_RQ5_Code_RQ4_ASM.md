# Hướng dẫn M2 — Code RQ5 + train RQ4 Assembly (3 run) + RQ4 Python Temp→Temp

> Nhóm NT521 — Nhóm 04. File này là hướng dẫn riêng cho **M2**.
> M2 phụ trách **code RQ5** và chạy **4 run RQ4**: 3 biến thể Assembly + 1 biến thể Python `Temp → Temp`.
>
> **CẬP NHẬT:** Code RQ5 (`--no_attention`, `--no_fusion`, `--no_residual`, `--no_l2_norm`)
> đã được implement sẵn trong `ExploitGen/ablation_rq4_rq5/` (tách riêng, không sửa code gốc).
> M2 không cần code lại: chỉ pull commit, review/smoke test và chạy
> `python ablation_rq4_rq5/train_ablation.py ...` thay cho `train_exploitgen.py`.
> Xem `ExploitGen/ablation_rq4_rq5/README.md`.

---

## 0. Thông tin chung

- Repo local: `D:\Study\NT521_LTAT\project\NT521_project`
- Thư mục chạy script: `ExploitGen/`
- Python local: từ `ExploitGen/` dùng `..\.venv\Scripts\python.exe`
- Colab: dùng tài khoản Colab riêng của M2, GPU **T4**.
- Dữ liệu: `data/<lang>/{train,dev,test}.csv`, các cột `raw_nl`, `temp_nl`, `raw_code`, `temp_code`.
- Test size: Python **375**, Assembly **305**.
- Không ghi đè checkpoint self:
  - `runs/python/checkpoint-best-rouge/pytorch_model.bin`
  - `runs/assembly/checkpoint-best-rouge/pytorch_model.bin`

### Siêu tham số dùng chung

```text
--epochs 50
--batch_size 16
--eval_batch_size 32
--lr 5e-5
--max_source_length 64
--max_target_length 64
--beam_size 10
--seed 42
```

Early-stop sau 3 lần eval không cải thiện ROUGE-W trên dev.

---

## 1. Mục tiêu của M2

### Phần code: RQ5 — Semantic Attention và Fusion

Cần thêm các cờ:

| Cờ | Ý nghĩa |
|---|---|
| `--no_attention` | Tắt Semantic Attention; lấy hidden state lớp cuối của encoder |
| `--no_fusion` | Tắt Fusion Layer; dùng phép cộng hai semantic vector |
| `--no_residual` | Không cộng residual trong nhánh fusion (kiểm tra thêm, mặc định vẫn bật) |
| `--no_l2_norm` | Tắt L2 normalization (tùy chọn, Table 8 không yêu cầu) |

Mặc định không truyền cờ nào phải tương đương checkpoint self hiện tại:
- `layer_attention=True`
- `fusion=True`
- `l2_norm=True`
- residual được cộng như công thức paper: `G + C_raw`

### Phần train
Trên tài khoản Colab của M2:

**RQ4 (dùng code do M1 bàn giao):**
1. Assembly `Raw → Raw`
2. Assembly `Raw → Temp`
3. Assembly `Temp → Temp`
4. Python `Temp → Temp`

Ước tính: **4–8 giờ GPU** (3 run Assembly khoảng 2–4 giờ; run Python khoảng 2–4 giờ).

---

## 2. Việc code cần làm (chi tiết)

### 2.1. Phối hợp với M1

- M1 làm `--input_format` trước.
- M2 đợi M1 merge (hoặc thống nhất branch), rồi thêm các cờ RQ5.
- Không sửa logic `input_format` của M1 nếu không cần.
- Kiểm tra `train_exploitgen.py` hiện đang hard-code:
  - Khi tạo `model`: `layer_attention=True, l2_norm=True, fusion=True`
  - Khi tạo `tester`: cũng hard-code các giá trị trên
- Bắt buộc truyền cùng cờ xuống **cả model train và tester**.

### 2.2. `model.py` — các nhánh ablation RQ5

#### (a) `--no_attention`

- `layer_attention=False`.
- Trong `Seq2Seq.forward`, thay vì gọi `attention_encoder(cls_embeddings)`, lấy `last_hidden_state` của encoder.

#### (b) `--no_fusion`

Code hiện tại khi `fusion=False` vẫn đi qua `fusion_single`:

```python
else:
    encoder_output = self.dropout(
        self.fusion_single(torch.cat([source_encoder_output, similarity_encoder_output], dim=-1))
    )
```

Điều này **chưa phải bỏ fusion** theo paper. Cần sửa nhánh `fusion=False`:

- Bỏ hoàn toàn `fusion_single` và các lớp `fusion1/2/3/fusion`.
- Cộng hai semantic vector:
  - Nếu `l2_norm=True`, chuẩn hóa hai vector trước hoặc làm theo mô tả paper; ghi rõ lựa chọn.
  - `encoder_output = source_encoder_output + similarity_encoder_output`
- Không cộng thêm `raw_source_outputs` lần nữa trong nhánh này (tránh lặp Raw vector).

#### (c) Residual

Hiện tại dòng này luôn chạy:

```python
encoder_output = raw_source_outputs + encoder_output
```

Cần:
- Khi `fusion=True` và `residual=True`: giữ công thức `G + C_raw` như paper.
- Khi `residual=False` (`--no_residual`): bỏ phép cộng residual.
- Khi `fusion=False`: đã dùng phép cộng hai vector ở trên, không cộng residual thêm lần nữa.

#### (d) Truyền tham số

Thêm vào `Seq2Seq.__init__` và `CodeBert_Seq2Seq.__init__`:
- `residual=True` (ngoài `layer_attention`, `l2_norm`, `fusion` đã có).

Đảm bảo `CodeBert_Seq2Seq.train()` và `.test()` dùng đúng flags. Lưu ý `train()` tạo `self.model = Seq2Seq(...)`; phải giữ các flags trong suốt vòng đời model.

### 2.3. `train_exploitgen.py` — thêm cờ RQ5

Thêm argparse:

```python
ap.add_argument("--no_attention", action="store_true")
ap.add_argument("--no_fusion", action="store_true")
ap.add_argument("--no_residual", action="store_true")
ap.add_argument("--no_l2_norm", action="store_true")
```

Map sang tham số model:

```python
layer_attention = not args.no_attention
fusion = not args.no_fusion
l2_norm = not args.no_l2_norm
residual = not args.no_residual
```

Truyền vào cả:
- `model = CodeBert_Seq2Seq(..., layer_attention=layer_attention, l2_norm=l2_norm, fusion=fusion, residual=residual)`
- `tester = CodeBert_Seq2Seq(..., layer_attention=layer_attention, l2_norm=l2_norm, fusion=fusion, residual=residual)`

Ghi các giá trị này vào `config.json` của từng run.

### 2.4. Kiểm tra

- `python -m py_compile model.py train_exploitgen.py`
- Mini dataset 8–16 dòng, chạy thử 4 tổ hợp:
  1. mặc định (SEM + FUS)
  2. `--no_attention` (FUS only)
  3. `--no_fusion` (SEM only)
  4. `--no_attention --no_fusion` (không SEM/không FUS)
- Mỗi tổ hợp phải forward + backward được, loss hữu hạn, không NaN.
- Mặc định không cờ phải cho luồng tương đương code cũ (có thể so config hoặc smoke test).

---

## 3. Train trên Colab của M2

### 3.1. Chuẩn bị

Theo `train_exploitgen_colab.ipynb`:
- Chọn T4 GPU.
- Clone/pull repo nhóm.
- Cài thư viện, tải `codebert-base`.
- Mount Drive riêng của M2, thư mục:
  - `MyDrive/NT521_ExploitGen/rq4/`

### 3.2. Chờ M1 bàn giao code `--input_format`

M2 cần commit của M1 trước khi chạy 4 run RQ4.

### 3.3. Ba run RQ4 Assembly

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --input_format raw2raw \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/assembly_raw2raw \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --input_format raw2temp \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/assembly_raw2temp \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang assembly \
  --input_format temp2temp \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/assembly_temp2temp \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

### 3.4. Run RQ4 Python `Temp → Temp`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --input_format temp2temp \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/python_temp2temp \
  --epochs 50 --batch_size 16 --eval_batch_size 32 --lr 5e-5 \
  --max_source_length 64 --max_target_length 64 --beam_size 10 --seed 42
```

Kiểm tra:
- Assembly mỗi run: `test_hyp.csv` có đúng **305** dòng.
- Python: đúng **375** dòng.
- Không dùng `--no_test`.
- Mỗi output dir cần có: `checkpoint-best-rouge/`, `test_output/test_hyp.csv`, `test_output/test_ref.csv`, `config.json`, `RUN.md`, log.

### 3.5. `RUN.md` mẫu

```markdown
# Run: rq4_assembly_raw2raw
- Người chạy: M2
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

## 4. Bàn giao

Gửi nhóm:
1. Commit hash code RQ5.
2. Hướng dẫn dùng 4 tổ hợp cờ RQ5 cho M3/M4.
3. Với 4 run RQ4:
   - `rq4/assembly_raw2raw`
   - `rq4/assembly_raw2temp`
   - `rq4/assembly_temp2temp`
   - `rq4/python_temp2temp`
   - `config.json`, `RUN.md`, `test_hyp.csv`, `test_ref.csv`.
4. Báo M3/M4 biết nếu có lỗi hoặc run nào phải chạy lại.

---

## 5. Checklist hoàn thành của M2

- [ ] Đã pull/merge code `--input_format` của M1.
- [ ] Thêm đủ 4 cờ RQ5 và truyền vào cả model + tester.
- [ ] `fusion=False` bỏ đúng fusion layer, không còn dùng `fusion_single`.
- [ ] Residual bật/tắt đúng; mặc định giữ nguyên self.
- [ ] `config.json` ghi đủ flags.
- [ ] Smoke test 4 tổ hợp RQ5 pass.
- [ ] Train xong 3 run Assembly RQ4.
- [ ] Train xong 1 run Python RQ4 `Temp → Temp`.
- [ ] Mỗi run có `RUN.md`, log, output đúng số dòng.
- [ ] Đã báo nhóm commit hash code RQ5 và vị trí kết quả.
