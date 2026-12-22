# Hướng dẫn M1 — RQ4: Code chính + train RQ4 Python (2 biến thể)

> Nhóm NT521 — Nhóm 04. File này là hướng dẫn riêng cho **M1**.
> M1 phụ trách **code RQ4** và chạy **2 run Python**: `Raw → Raw`, `Raw → Temp`.
>
> **CẬP NHẬT:** Code RQ4 đã được implement sẵn trong `ExploitGen/ablation_rq4_rq5/`
> (tách riêng, không sửa `model.py`/`train_exploitgen.py` gốc). M1 không cần code lại:
> chỉ pull commit, review/smoke test nhánh `--input_format` và chạy
> `python ablation_rq4_rq5/train_ablation.py ...` thay cho `train_exploitgen.py`.
> Xem `ExploitGen/ablation_rq4_rq5/README.md`.

---

## 0. Thông tin chung

- Repo local: `D:\Study\NT521_LTAT\project\NT521_project`
- Thư mục chạy script: `ExploitGen/`
- Python local: từ `ExploitGen/` dùng `..\.venv\Scripts\python.exe`
- Colab: dùng tài khoản Colab riêng của M1, GPU **T4**.
- Dữ liệu: `data/<lang>/{train,dev,test}.csv`, gồm 4 cột:
  - `raw_nl`
  - `temp_nl`
  - `raw_code`
  - `temp_code`
- Kích thước test:
  - Python: 375 mẫu
  - Assembly: 305 mẫu
- Checkpoint `self` hiện có (không được ghi đè):
  - `runs/python/checkpoint-best-rouge/pytorch_model.bin`
  - `runs/assembly/checkpoint-best-rouge/pytorch_model.bin`

### Siêu tham số dùng chung cho mọi run ablation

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

Early-stop: sau 3 lần eval không cải thiện ROUGE-W trên dev thì dừng (đang có sẵn trong `model.py`).

---

## 1. Mục tiêu của M1

### Phần code
Bổ sung cờ `--input_format` để huấn luyện 4 định dạng đầu vào của RQ4:

| `--input_format` | Input chính | Input phụ | Target |
|---|---|---|---|
| `raw2raw` | `raw_nl` | không dùng | `raw_code` |
| `raw2temp` | `raw_nl` | không dùng | `temp_code` |
| `temp2temp` | `temp_nl` | không dùng | `temp_code` |
| `dual2temp` | `raw_nl` | `temp_nl` | `temp_code` |

Mặc định phải là `dual2temp` để giữ nguyên hành vi checkpoint self cũ.

### Phần train
Chạy trên tài khoản Colab của M1:

1. RQ4 Python `Raw → Raw`
2. RQ4 Python `Raw → Temp`

Ước tính: **4–8 giờ GPU** cho 2 run.

---

## 2. Việc code cần làm (chi tiết)

### 2.1. Chốt interface với M2 trước khi sửa

M1 và M2 cùng sửa `model.py` + `train_exploitgen.py`. Trước khi code, thống nhất:

- M1 sở hữu các thay đổi liên quan `input_format`.
- M2 sở hữu các cờ `--no_attention`, `--no_fusion`, `--no_residual`, `--no_l2_norm`.
- Không tự ý sửa phần của nhau khi chưa báo.
- Thứ tự merge đề xuất: M1 merge trước → M2 pull rồi thêm cờ RQ5.

### 2.2. `utils/__init__.py` — đọc dữ liệu theo `input_format`

Hiện tại `read_examples(filename)` cố định:
- `source = raw_nl`
- `similarity = temp_nl`
- `target = temp_code`

Cần sửa để nhận thêm tham số `input_format` (hoặc `source_col`, `sim_col`, `target_col`) và map đúng:

```python
if input_format == "raw2raw":
    source_col, sim_col, target_col = "raw_nl", None, "raw_code"
elif input_format == "raw2temp":
    source_col, sim_col, target_col = "raw_nl", None, "temp_code"
elif input_format == "temp2temp":
    source_col, sim_col, target_col = "temp_nl", None, "temp_code"
else:  # dual2temp
    source_col, sim_col, target_col = "raw_nl", "temp_nl", "temp_code"
```

Yêu cầu:
- Khi `sim_col is None`, đặt `similarity = ""` để không crash tokenizer.
- `convert_examples_to_features` giữ nguyên, nhưng nếu `similarity == ""` thì vẫn tạo `similarity_ids` rỗng hợp lệ.
- Không làm thay đổi kết quả của `dual2temp`.

### 2.3. `model.py` — nhánh 1 encoder

Hiện tại `Seq2Seq.forward` luôn chạy cả `raw_encoder` và `encoder` (Temp Encoder) rồi fusion.

Cần bổ sung chế độ dùng **chỉ 1 encoder**:

- `raw2raw`, `raw2temp`: chỉ dùng `raw_encoder` (Raw Encoder).
- `temp2temp`: chỉ dùng `encoder` (Temp Encoder).
- `dual2temp`: giữ nguyên luồng hiện tại (2 encoder + attention + fusion + residual).

Gợi ý thiết kế:
- Thêm tham số `input_format="dual2temp"` cho `Seq2Seq` và `CodeBert_Seq2Seq`.
- Trong `Seq2Seq.forward`:
  - Nếu `input_format in ("raw2raw", "raw2temp")`:
    - chỉ chạy `raw_encoder(source_ids, ...)`;
    - áp dụng `layer_attention` như mặc định (`layer_attention=True`);
    - lấy `source_encoder_output` đưa thẳng vào decoder, **không fusion** (vì chỉ có một encoder).
  - Nếu `input_format == "temp2temp"`:
    - chỉ chạy Temp Encoder (`self.encoder(similarity_ids, ...)` hoặc map `source_ids` sang encoder tùy cách bạn chọn);
    - áp dụng `layer_attention`;
    - đưa output vào decoder, không fusion.
  - Nếu `input_format == "dual2temp"`:
    - giữ nguyên code hiện tại.
- Decoder vẫn dùng embedding/tokenizer như cũ.

Lưu ý:
- Không thay đổi kiến trúc mặc định của `dual2temp` để tránh làm lệch checkpoint self.
- Với `raw2raw`, output là `raw_code` nên **không decanonicalize**.
- Với `raw2temp`, output là `temp_code` nên khi đánh giá mới cần decanonicalize.

### 2.4. `train_exploitgen.py` — thêm cờ `--input_format`

Thêm:

```python
ap.add_argument(
    "--input_format",
    choices=["raw2raw", "raw2temp", "temp2temp", "dual2temp"],
    default="dual2temp",
)
```

Truyền `input_format=args.input_format` vào:
- `read_examples` trong lúc train/dev/test (nên truyền qua biến cấu hình của model để tránh sửa rời rạc).
- `CodeBert_Seq2Seq` khi khởi tạo model.
- `CodeBert_Seq2Seq` khi tạo `tester` sau train.

### 2.5. Lưu config của từng run

Ngay sau `args = ap.parse_args()`, tạo thư mục output và ghi `config.json`:

```python
os.makedirs(out_dir, exist_ok=True)
import json
with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
    json.dump(vars(args), f, ensure_ascii=False, indent=2)
```

Việc này giúp M3/M4 biết chính xác từng run đã dùng cờ gì.

### 2.6. Kiểm tra trước khi bàn giao

- Chạy `python -m py_compile model.py utils/__init__.py train_exploitgen.py`.
- Tạo một mini dataset 8–16 dòng trong thư mục tạm (không commit) và chạy smoke test `--epochs 1 --batch_size 2 --no_eval --no_test` cho cả 4 `input_format`; đảm bảo có loss và không crash.
- Chạy thử `dual2temp` trên mini dataset: phải cho kết quả/luồng giống code cũ.
- Báo M2 review nhanh trước khi merge.

---

## 3. Train trên Colab của M1

### 3.1. Chuẩn bị Colab

Làm theo `train_exploitgen_colab.ipynb`:
1. Chọn Runtime → Change runtime type → **T4 GPU**.
2. Clone/pull repo nhóm.
3. Cài thư viện cần thiết.
4. Tải `microsoft/codebert-base` về thư mục local `codebert-base` (theo cell 4 của notebook).
5. Vào thư mục `ExploitGen/`.
6. Mount Google Drive của tài khoản M1 để lưu checkpoint:
   - thư mục gợi ý: `MyDrive/NT521_ExploitGen/rq4/`

Kiểm tra nhanh:

```bash
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"
```

### 3.2. Run 1 — Python `Raw → Raw`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --input_format raw2raw \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/python_raw2raw \
  --epochs 50 \
  --batch_size 16 \
  --eval_batch_size 32 \
  --lr 5e-5 \
  --max_source_length 64 \
  --max_target_length 64 \
  --beam_size 10 \
  --seed 42
```

### 3.3. Run 2 — Python `Raw → Temp`

```bash
python ablation_rq4_rq5/train_ablation.py \
  --lang python \
  --input_format raw2temp \
  --model_path codebert-base \
  --output_dir /content/drive/MyDrive/NT521_ExploitGen/rq4/python_raw2temp \
  --epochs 50 \
  --batch_size 16 \
  --eval_batch_size 32 \
  --lr 5e-5 \
  --max_source_length 64 \
  --max_target_length 64 \
  --beam_size 10 \
  --seed 42
```

Lưu ý:
- Không dùng `--no_test`; script cần tự chạy test để sinh `test_hyp.csv` / `test_ref.csv`.
- Nếu phiên Colab ngắt sau khi đã có `checkpoint-best-rouge` nhưng chưa test, **không train lại**: báo M1/M2/M3 để chạy riêng bước test hoặc dùng script nạp checkpoint.
- Sau mỗi run, kiểm tra trong `<output_dir>/test_output/` có:
  - `test_hyp.csv`
  - `test_ref.csv`
- Với `raw2raw`, `test_hyp.csv` là mã raw dự đoán; với `raw2temp`, `test_hyp.csv` là `temp_code` (M3 sẽ decanonicalize khi chấm).

### 3.4. Lưu bằng chứng từng run

Tạo `<output_dir>/RUN.md` với nội dung:

```markdown
# Run: rq4_python_raw2raw
- Người chạy: M1
- Ngày/giờ:
- Commit code:
- Lệnh chạy:
- Thời gian train thực tế:
- Epoch dừng (nếu early-stop):
- Best dev ROUGE-W:
- Đường dẫn checkpoint:
- Đường dẫn test_output:
- Ghi chú/lỗi:
```

Đồng thời giữ lại `config.json` và log terminal (copy vào Drive hoặc file `train.log`).

---

## 4. Bàn giao cho M2/M3/M4

Khi xong code + 2 run, gửi vào nhóm:

1. Commit hash chứa code `--input_format`.
2. Hướng dẫn ngắn cách gọi 4 chế độ `input_format`.
3. Với mỗi run:
   - thư mục `rq4/python_raw2raw`
   - thư mục `rq4/python_raw2temp`
   - `config.json`
   - `RUN.md`
   - `test_output/test_hyp.csv`, `test_output/test_ref.csv`
4. Xác nhận số dòng dự đoán:
   - Python `test_hyp.csv`: đúng **375** dòng.

M3 sẽ là người chấm điểm chính; M2 cần commit code M1 để chạy các biến thể Assembly RQ4.

---

## 5. Checklist hoàn thành của M1

- [ ] Đã thống nhất interface cờ với M2.
- [ ] `--input_format` chạy được cho cả 4 lựa chọn.
- [ ] Mặc định `dual2temp` không làm thay đổi luồng self cũ.
- [ ] `config.json` được ghi cho từng run.
- [ ] Smoke test 4 chế độ thành công.
- [ ] Train xong `python_raw2raw`, có checkpoint + test output.
- [ ] Train xong `python_raw2temp`, có checkpoint + test output.
- [ ] Mỗi run có `RUN.md`, log, config.
- [ ] Đã báo nhóm commit hash và nơi lưu kết quả.
