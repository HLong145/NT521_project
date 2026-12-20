# -*- coding: utf-8 -*-
"""Phần 3 báo cáo: Chương 4 — Các hướng mở rộng (Tiêu chí 4)."""


def chapter4(R):
    R.h1("CHƯƠNG 4. CÁC HƯỚNG MỞ RỘNG (TIÊU CHÍ 4)")
    R.p("Chương này trình bày ba phần mở rộng ngoài phạm vi bài báo gốc: **Hướng A** — bộ dữ "
        "liệu CVE mới 2024–2026 và đánh giá tổng quát hóa; **Hướng B1** — benchmark LLM zero-shot "
        "làm baseline hiện đại; **Hướng B2** — validator hai lớp (cú pháp tĩnh + sandbox). Các "
        "phần này đều có mã nguồn và dữ liệu tái lập được trong kho mã, đồng thời được đưa vào "
        "tab tương ứng của ứng dụng demo.")

    # ------------------------------------------------------------------ 4.1
    R.h2("4.1. Hướng A — Bộ dữ liệu CVE 2024–2026 và đánh giá domain shift")
    R.p("**Động lực.** Bộ dữ liệu của bài báo được xây dựng từ các mẫu khá ngắn (median 37 ký "
        "tự ở Python), trong khi các lỗ hổng thực tế được công bố gần đây thường đi kèm PoC dài "
        "hàng nghìn ký tự, đa tệp và dùng thư viện hiện đại. Nhóm thu thập một bộ dữ liệu mới "
        "hoàn toàn để trả lời câu hỏi: **mô hình ExploitGen tái hiện có tổng quát hóa sang PoC "
        "CVE thật không?**")
    R.p("**Phương pháp thu thập.** `collect_cve.py` tải danh mục Exploit-DB "
        "(`files_exploits.csv`, khoảng 10,7 MB, lưu cache tạm), lọc tệp `.py` có mã CVE và ngày "
        "công bố từ 2024-01-01, phân nhóm theo năm CVE-ID, chọn 30 mẫu theo tỷ lệ 15/10/5 cho "
        "các năm 2026/2025/2024 (ưu tiên mẫu mới), tải PoC gốc từ GitLab Exploit-DB và truy vấn "
        "mô tả tiếng Anh + tiêu đề CVE qua **CVE Services API** (`cveawg.mitre.org`). Mỗi mẫu "
        "được chạy qua `OurCanonical` để tạo `raw_nl`, `temp_nl`, `raw_code`, `temp_code`, "
        "`slot_map` và kiểm tra vòng khôi phục (roundtrip similarity bằng `difflib`). Kết quả "
        "gồm 3.000+ dòng dữ liệu CSV, 30 tệp PoC gốc trong `data/cve_new/poc/` và `stats.json`.")
    R.p("**Kết quả thống kê.** Bộ dữ liệu có 30 mẫu PoC Python thật; năm CVE-ID phân bố "
        "2026: 15, 2025: 10, 2024: 5 (25/30 là 2025–2026); ngày công bố PoC trên Exploit-DB từ "
        "30-04-2026 đến 11-11-2026; loại phổ biến là webapps (22) và remote (5). Có 29/30 mẫu "
        "tìm được mô tả CVE từ API. Canonicalization thành công trên **30/30** mẫu; roundtrip "
        "similarity trung bình **0,9776**, 26/30 mẫu ≥ 0,95, thấp nhất 0,831 (các mẫu PHP nhiều "
        "chuỗi động). Độ dài mã: nhỏ nhất 1.640, trung vị 5.988, lớn nhất 17.916 ký tự — lớn hơn "
        "hai bậc so với tập in-domain. Thời gian trung bình của bước trích intent là 2,27 giây/mẫu.")
    R.table(["Thuộc tính", "Giá trị"],
            [["Tổng số mẫu", "30 PoC Python thật (Exploit-DB)"],
             ["Phân bố theo năm CVE-ID", "2024: 5 · 2025: 10 · 2026: 15"],
             ["Loại exploit", "webapps: 22 · remote: 5 · hardware: 2 · dos: 1"],
             ["Nền tảng", "multiple: 20 · php: 5 · hardware: 2 · python: 1 · windows: 1 · typescript: 1"],
             ["Ngày công bố PoC (Exploit-DB)", "2026-04-30 → 2026-11-11"],
             ["Mô tả CVE (CVE Services API)", "29/30 mẫu"],
             ["Canonicalize thành công", "30/30 (100%)"],
             ["Roundtrip similarity", "trung bình 0,9776 · 26/30 ≥ 0,95 · nhỏ nhất 0,831"],
             ["Độ dài mã (ký tự)", "nhỏ nhất 1.640 · trung vị 5.988 · lớn nhất 17.916"],
             ["Số slot trung bình", "6,47 slot/mẫu"],
             ["Thời gian stdz_intent", "2,27 giây/mẫu (CPU)"]],
            "Thống kê bộ dữ liệu CVE mới 2024–2026 do nhóm thu thập.", widths=[5.0, 9.6], font_size=10.2)
    R.figure("fig_cve_stats.png",
             "Phân bố 30 mẫu CVE 2024–2026 theo năm, loại exploit và nền tảng.", width_cm=16.2)

    R.p("**Domain shift.** Để định lượng mức lệch phân phối, `eval_cve_new.py` dùng tokenizer "
        "CodeBERT để thống kê độ dài NL và mã giữa ba tập: train Python, test Python và CVE "
        "mới (Bảng 4.2, Hình 4.2). Trong khi NL giữ độ dài tương đương (trung vị 17–18 token), "
        "mã CVE mới dài gấp **~46 lần** mã test (512 so với 11 token trung vị); 100% mã CVE vượt "
        "giới hạn 64 token của mô hình, còn ở tập test chỉ 3,5%.")
    R.table(["Tập dữ liệu", "N", "NL (ký tự, median)", "Mã (ký tự, median)", "Mã (dòng, median)",
             "NL token (median)", "Mã token (median)", "NL > 64 token", "Mã > 64 token"],
            [["Train Python", "14.790", "71", "37 (max 3.755)", "1", "17", "12", "1,3%", "1,0%"],
             ["Test Python", "375", "56", "26 (max 181)", "1", "14", "11", "3,7%", "3,5%"],
             ["**CVE mới 2024–2026**", "**30**", "**59**", "**5.988 (max 17.916)**", "**170**", "**18**",
              "**512**", "**0%**", "**100%**"]],
            "Đối chiếu phân phối độ dài giữa dữ liệu huấn luyện/test và bộ CVE mới (token BPE CodeBERT).",
            widths=[2.4, 1.0, 1.5, 1.9, 1.4, 1.3, 1.5, 1.2, 1.2], font_size=8.8, header_size=8.8)
    R.figure("fig_domain_shift.png",
             "Domain shift: độ dài mã (thang log) và tỷ lệ mẫu vượt giới hạn 64 token của CodeBERT.",
             width_cm=16.0)

    R.p("**Đánh giá zero-shot trên 30 CVE mới.** Nhóm cho mô hình ExploitGen tự huấn luyện "
        "sinh mã trực tiếp từ `raw_nl` (beam size 2, CPU, tổng 60,1 giây cho 30 mẫu) rồi so sánh "
        "mã canonical với `temp_code` và mã sau decanonicalize với `raw_code` (Bảng 4.3).")
    R.table(["Đầu ra so với tham chiếu", "N", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)", "Syntax-valid"],
            [["Canonical vs `temp_code`", "30", "0,00", "0,12", "0,00", "40,0%"],
             ["Decanonical vs `raw_code`", "30", "0,00", "0,11", "0,00", "40,0%"]],
            "ExploitGen tự huấn luyện zero-shot trên bộ CVE 2024–2026 (beam = 2, ≤ 64 token).",
            widths=[4.6, 1.2, 2.2, 2.4, 1.8, 2.4], font_size=10.2)
    R.p("Một số ví dụ minh họa sự thất bại của mô hình trên mẫu dài (mã canonical và mã sau "
        "decanonicalize):")
    R.bullets([
        "CVE-2026-59726 (Ruflo MCP Bridge 3.16.2 RCE): canonical `return var0 . var3 var4 var5` → "
        "decanonical `return Ruflo.Bridge 'RufRoot' Unauthenticated` — dù tên sản phẩm được khôi "
        "phục đúng một phần, câu lệnh là mã Python không hợp lệ.",
        "CVE-2026-87902 (WordPress 7.0.2 Path Traversal): `WordPress.7.0.2(Path, Travesal)` — "
        "trông giống chuỗi mô tả của gói phần mềm hơn là thao tác khai thác.",
        "CVE-2026-69137 (SuiteCRM): `SuiteCRM.var1(var3, Authenticated Forgery)` — placeholder "
        "còn sót lại trong output decanonicalize do số lượng slot không khớp.",
    ])
    R.note("Kết luận Hướng A:", "ExploitGen không tổng quát hóa tự động sang PoC CVE dài: EM = 0%, "
           "BLEU-4 ≈ 0%, syntax-valid chỉ 40% và output có xu hướng “nhại” lại tên sản phẩm từ "
           "mô tả. Nguyên nhân trực tiếp là giới hạn 64 token (100% mã CVE vượt ngưỡng) và cấu "
           "trúc PoC khác xa phân phối huấn luyện. Bộ dữ liệu 30 mẫu vẫn có giá trị như một "
           "benchmark out-of-distribution và đầu vào cho hướng hybrid (LLM + template + validator). "
           "Dữ liệu, script và báo cáo chi tiết tại `data/cve_new/` và `result/cve_new_analysis.md`.")

    # ------------------------------------------------------------------ 4.2
    R.h2("4.2. Hướng B1 — Benchmark LLM zero-shot (DeepSeek V4.1 Flash)")
    R.p("**Thiết kế.** Nhóm đánh giá một LLM hiện đại làm baseline hiện đại cho bài toán sinh mã "
        "khai thác: **DeepSeek V4.1 Flash** (`opencode/deepseek-v4.1-flash-free`), gọi qua "
        "OpenCode subagent, **zero-shot, 1 lượt, không dùng tool/công cụ**, không few-shot. Với "
        "tập CVE, prompt gồm `raw_nl` (tiêu đề/mô tả ngắn) và `cve_description` "
        "(tối đa 900 ký tự), yêu cầu viết script Python PoC hoàn chỉnh ngắn gọn (~20–50 dòng). "
        "Với tập Python test, nhóm lấy 50/375 mẫu theo `seed = 42` (danh sách index lưu trong "
        "`llm_benchmark.py`), prompt yêu cầu đoạn mã Python ngắn 1–5 dòng tương ứng mô tả "
        "`raw_nl`. Đầu ra được trích khỏi markdown fence, lưu dạng JSONL `{id, code}` rồi chấm "
        "bằng cùng bộ hàm metric của RQ1 với reference `data/python/test.csv` cột `raw_code`.")
    R.code("python llm_benchmark.py --prepare\n"
           "# Subagent DeepSeek sinh JSONL: result/llm_bench/deepseek_cve.jsonl (30)\n"
           "#                              result/llm_bench/deepseek_python_test50.jsonl (50)\n"
           "python llm_benchmark.py --score --dataset cve \\\n"
           "  --answers result\\llm_bench\\deepseek_cve.jsonl --label \"DeepSeek V4.1 Flash (subagent)\"\n"
           "python llm_benchmark.py --score --dataset python_test50 \\\n"
           "  --answers result\\llm_bench\\deepseek_python_test50.jsonl --label \"DeepSeek V4.1 Flash (subagent)\"\n"
           "python llm_benchmark.py --score_self   # ExploitGen (self) trên cùng 50 mẫu seed 42")
    R.p("**Kết quả trên 30 CVE mới** (N = 30, tham chiếu `raw_code`).")
    R.table(["Mô hình", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)", "Syntax-valid (%)", "Ký tự TB"],
            [["ExploitGen (self) canonical vs `temp_code`", "0,00", "0,12", "0,0", "40,0", "— (≤64 token)"],
             ["ExploitGen (self) decanonical vs `raw_code`", "0,00", "0,11", "0,0", "40,0", "— (≤64 token)"],
             ["**DeepSeek V4.1 Flash (zero-shot)**", "**6,64**", "**1,85**", "**0,00**", "**100,0 (30/30)**", "**1.234,8**"]],
            "Hướng B1 — So sánh ExploitGen tự huấn luyện và DeepSeek V4.1 Flash zero-shot trên bộ CVE 2024–2026. "
            "Khi chấm DeepSeek trên CVE, tokenizer fallback ở reference 22/30 và prediction 7/30 dòng (giữ nguyên chuỗi gốc).",
            widths=[5.0, 1.9, 2.0, 1.7, 2.4, 2.2], font_size=9.8)
    R.p("**Kết quả trên 50 mẫu Python test** (seed = 42, tham chiếu `data/python/test.csv` cột `raw_code`).")
    R.table(["Mô hình", "N", "BLEU-4 (%)", "ROUGE-W (%)", "EM (%)", "Syntax-valid", "Ký tự TB"],
            [["ExploitGen (self) — cùng 50 mẫu", "50", "77,64", "66,29", "36,00", "76,0%", "32,4"],
             ["**DeepSeek V4.1 Flash (zero-shot)**", "50", "**90,14**", "**70,44**", "**58,00**",
              "**80,0%**", "37,1"],
             ["ExploitGen (self) — toàn 375 mẫu (RQ1, tham khảo)", "375", "82,06", "70,69", "54,67",
              "—", "—"]],
            "Hướng B1 — So sánh trên tập Python test (50 mẫu chọn cố định seed 42).",
            widths=[4.6, 1.0, 1.9, 2.0, 1.7, 2.0, 1.6], font_size=9.8)
    R.figure("fig_llm_benchmark.png",
             "Benchmark LLM zero-shot: trên CVE dài cả hai gần như thất bại về so khớp bề mặt "
             "(DeepSeek BLEU-4 6,64 nhưng EM = 0); trên Python snippet ngắn DeepSeek vượt "
             "ExploitGen ở cả bốn chỉ số (BLEU-4 90,14 vs 77,64; ROUGE-W 70,44 vs 66,29; EM "
             "58,00 vs 36,00; syntax-valid 80% vs 76%).",
             width_cm=16.0)
    R.p("**Nhận xét trung thực.** (1) Trong miền Python snippet ngắn, DeepSeek zero-shot vượt "
        "ExploitGen tự huấn luyện ở cả bốn chỉ số: BLEU-4 (90,14 vs 77,64), ROUGE-W (70,44 vs "
        "66,29), EM (58,00 vs 36,00) và syntax-valid (80% vs 76%). Điều này cho thấy lợi thế của "
        "LLM ở miền snippet ngắn, dù cần lưu ý 50/375 mẫu (13,3%) là tập con nên metric có thể "
        "dao động và LLM có nguy cơ nhiễm dữ liệu tiền huấn luyện (ExploitGen/CodeXGLUE/Exploit-DB "
        "đều công khai trên Internet). (2) Trên CVE dài OOD, cả hai mô hình đều gần 0 về trùng "
        "khớp bề mặt (EM = 0; ExploitGen 0,00 / 0,11, DeepSeek 6,64 / 1,85; lưu ý 22/30 ref và "
        "7/30 prediction fallback tokenizer), nhưng LLM có lợi thế rõ rệt về độ hoàn chỉnh cú "
        "pháp (100% so với 40%) và độ dài output (1.234,8 ký tự so với ≤ 64 token). Điều này cho "
        "thấy BLEU/ROUGE/EM không đủ phản ánh chất lượng mã dài; cần bổ sung syntax-valid, thực "
        "thi sandbox và đánh giá ngữ nghĩa có thể kiểm chứng tự động trong tương lai. (3) "
        "Benchmark chỉ dùng một LLM; so sánh nhiều LLM (đóng/mở, API/trọng số mở) là hướng phát "
        "triển tiếp theo.")

    # ------------------------------------------------------------------ 4.3
    R.h2("4.3. Hướng B2 — Validator cú pháp và sandbox")
    R.p("**Động lực.** Các độ đo bề mặt không cho biết mã sinh ra có phân tích cú pháp được hay "
        "không, chứ chưa nói đến chạy được. Nhóm hiện thực `validator.py` gồm hai lớp: lớp tĩnh "
        "luôn chạy, lớp sandbox tuỳ chọn khi cần thực thi. Hàm chính trả về một đối tượng JSON "
        "thống nhất: “`language`, `code`, `static: {syntax_ok, checker, message, ...}`, "
        "`sandbox: {executed, returncode, stdout, timed_out}`”, dùng được cả như thư viện lẫn "
        "công cụ dòng lệnh.")
    R.figure("fig_validator.png",
             "Thiết kế validator hai lớp (Hướng B2) và tỷ lệ mã sinh ra vượt kiểm tra cú pháp.", width_cm=15.8)
    R.table(["Ngôn ngữ", "Phương pháp kiểm tra cú pháp tĩnh", "Số mẫu", "Syntax-valid", "Tỷ lệ"],
            [["Python", "`ast.parse(code)` (bộ phân tích chính thức của CPython)", "375", "288", "**76,8%**"],
             ["Assembly", "`nasm -f bin` (prefix `BITS 32`); fallback heuristic kiểm tra cú pháp "
              "lệnh/toán hạng khi thiếu nasm", "305", "171", "**56,07%**"]],
            "Hướng B2 — Tỷ lệ mã sinh ra vượt vòng kiểm tra cú pháp tĩnh ở chế độ strict/raw trên hai ngôn ngữ.",
            widths=[2.0, 7.2, 1.5, 2.0, 1.9], font_size=10)
    R.p("Kết quả cho thấy **23,2% mã Python** sinh ra không parse được; với Assembly, tỷ lệ cú "
        "pháp hợp lệ chỉ **56,07%**. Cần giải thích công bằng rằng đầu ra của mô hình trên "
        "Assembly là các đoạn mã chưa hoàn chỉnh (fragment), còn chứa chuỗi `\\n` dạng literal "
        "và placeholder `varN` chưa decanonicalize, nên bị NASM từ chối vì lý do cấu trúc hơn "
        "là do mô hình sinh sai hoàn toàn. Vì vậy validator dùng để lọc và hiển thị cảnh báo "
        "trong demo, không dùng làm metric duy nhất để kết luận.")
    R.p("**Phân biệt với RQ2 (Mục 3.6).** Bảng trên là kết quả của `validator.py` ở chế độ "
        "strict/raw: Python chỉ `ast.parse` nguyên văn, Assembly không chuẩn hóa literal `\\n` và "
        "không chấp nhận nhãn chưa định nghĩa. Khi dùng checker fragment-tolerant của RQ2 (bọc "
        "snippet Python trong hàm/vòng lặp, chuẩn hóa `\\n` và chấp nhận fragment Assembly), tỷ lệ "
        "syntax-valid của ExploitGen self tăng lên 93,87% (Python) và 92,79% (Assembly); tỷ lệ "
        "strict tương ứng là 76,80% và 69,84%. Hai con số phục vụ hai mục đích khác nhau và "
        "không thay thế nhau.")
    R.p("**Lớp sandbox.** Khi `execute=True`, mã được ghi ra thư mục tạm riêng, chạy bằng "
        "subprocess với giới hạn thời gian (mặc định 5 giây), biến môi trường không chứa bí mật "
        "và `TEMP/TMP` trỏ vào thư mục tạm; chế độ Docker (tuỳ chọn khi runtime khả dụng) dùng "
        "`--network none --memory 256m --cap-drop ALL`. Hiện máy phát triển chỉ xác nhận có "
        "`docker.exe` chứ chưa kiểm chứng daemon/runtime, nên chế độ Docker được ghi nhận là "
        "tuỳ chọn chưa chạy end-to-end.")
    R.code("from validator import validate\n"
           "res = validate('python', code, execute=False, timeout=5)\n"
           "print(res['static']['syntax_ok'], res['static']['message'])\n\n"
           "# CLI:\n"
           "python validator.py --lang python --file demo.py\n"
           "python validator.py --lang python --batch preds.csv --execute --timeout 5")
    R.p("**Đối chiếu Tiêu chí 4.** Nhóm hoàn thành cả ba hướng bonus với mức độ khác nhau: "
        "Hướng A (dữ liệu mới + đánh giá ngoài miền) hoàn chỉnh; Hướng B2 (validator/sandbox) "
        "hoàn chỉnh ở lớp tĩnh và sandbox subprocess; Hướng B1 (LLM benchmark) hoàn chỉnh trên "
        "tập đánh giá nhưng quy mô còn nhỏ (1 LLM, 80 mẫu). Bảng 4.7 tóm tắt kết quả và nguồn "
        "tệp sinh ra.")
    R.table(["Hướng TC4", "Kết quả chính", "Tệp sinh ra"],
            [["A — CVE mới 2024–2026",
              "30 PoC thật; canonical 30/30; roundtrip 0,9776; domain shift ×46 token; zero-shot EM = 0%; syntax 40%",
              "`data/cve_new/*`, `result/cve_new_analysis.md/.json`"],
             ["B1 — LLM benchmark",
              "DeepSeek V4.1 Flash zero-shot: Python-50 vượt ExploitGen ở cả bốn chỉ số (BLEU-4 90,14 vs 77,64; ROUGE-W/EM 70,44/58,00 vs 66,29/36,00; syntax 80% vs 76%); CVE: BLEU-4 6,64, EM 0%, syntax 100%",
              "`result/llm_bench/*`, `llm_benchmark.py`"],
             ["B2 — Validator/sandbox",
              "ast.parse: 76,8% Python; nasm: 56,07% Assembly; sandbox subprocess timeout 5s, Docker tuỳ chọn",
              "`validator.py`"]],
            "Tổng hợp các phần mở rộng Tiêu chí 4 của nhóm.", widths=[2.8, 8.0, 4.8], font_size=9.5)
