# Kịch bản thuyết trình & Ngân hàng Q&A — Nhóm 04 (NT521)

> Thời lượng đề xuất: **10–12 phút trình bày + 5–8 phút Q&A**.
> File slide: `NT521_Nhom04_Slide.pptx` (22 slide). Báo cáo đầy đủ: `NT521_Nhom04_BaoCao.pdf` (48 trang).

## 1. Phân bổ thời gian

| Slide | Nội dung | Thời lượng gợi ý |
|---|---|---|
| 1 | Mở đầu, giới thiệu nhóm | 0:30 |
| 2 | Đặt vấn đề (mô tả gần, mã khai thác xa) | 0:45 |
| 3 | Phương pháp canonicalization (ví dụ trích từ bài báo) | 1:15 |
| 4 | Kiến trúc tổng quan — Fig. 2 trích từ bài báo | 1:00 |
| 5 | Kiến trúc chi tiết — Fig. 5 trích từ bài báo | 1:00 |
| 6 | Ví dụ input → output (mẫu 42: mô tả NL → mã Python) | 0:45 |
| 7 | Những việc nhóm đã làm (liệt kê đơn giản, không theo RQ) | 0:45 |
| 8–10 | Kết quả (Assembly, Python, độ tin cậy + Wilcoxon 17/18 test) | 2:15 |
| 11 | Phân tích lỗi | 0:45 |
| 12 | RQ2 (tự động): kiểm tra cú pháp | 0:40 |
| 13 | RQ3: ảnh hưởng độ dài NL/mã tới ROUGE-W | 0:40 |
| 14 | Phát hiện kỹ thuật khi tái lập | 0:45 |
| 15 | Divider Phần hai — ba hướng mở rộng | 0:15 |
| 16–17 | Hướng A: bộ CVE 2024–2026, domain shift, zero-shot | 1:30 |
| 18 | Hướng B1: LLM benchmark DeepSeek V4.1 Flash | 1:00 |
| 19 | Hướng B2: Validator cú pháp + sandbox (strict/raw) | 0:45 |
| 20 | Demo: tab Sinh mã (chạy thật trên CPU, mẫu 42) | 0:45 |
| 21 | Giới hạn & điểm mạnh phương pháp | 0:45 |
| 22 | Kết luận & mời Q&A | 0:30 |

> Ghi chú: mỗi slide đã có speaker notes tương ứng trong file PPTX (chế độ Notes Page / trình bày Presenter View).
> Slide 3 dùng ví dụ canonicalization trích từ bài báo; slide 4–5 dùng nguyên Fig. 2 và Fig. 5 trích từ PDF bài báo gốc (Yang et al., JSS 197, 2023). Slide 6 là ví dụ input → output thật (mẫu 42); slide 7 liệt kê các việc đã làm; slide 12–13 trình bày kết quả RQ2 (chỉ kiểm tra cú pháp tự động, không human review) và RQ3 (phân tích mô tả theo độ dài).

## 2. Mở đầu & kết thúc (câu mẫu)

**Mở đầu (slide 1):**
“Kính chào thầy Phan Thế Duy và các bạn. Nhóm 04 gồm bốn thành viên: Nguyễn Hoàng Long, Lâm Tú Lan, Nguyễn Lê Thành Nam và Dương Phạm Trần Nguyên. Hôm nay nhóm trình bày việc tái hiện và mở rộng phương pháp ExploitGen — sinh mã khai thác dựa trên CodeBERT với template augmentation, công bố trên Journal of Systems and Software năm 2023. Trình bày gồm: kết quả tái hiện RQ1 có kiểm chứng, bổ sung RQ2 (kiểm tra cú pháp tự động, không human review) và RQ3 (ảnh hưởng độ dài), phân tích lỗi, bốn phần mở rộng ở Tiêu chí 4 và bản demo chạy trên CPU. Nhóm cũng nêu thẳng những phần chưa làm được là RQ4–RQ6 và phần ngữ nghĩa của RQ2.”

**Kết thúc (slide 22):**
“Ba thông điệp nhóm muốn gửi lại: một, RQ1 đã tái hiện có kiểm chứng: Assembly xếp thứ hai BLEU/ROUGE nhưng thứ ba EM, Python xếp thứ tư ở cả ba độ đo, thấp hơn ExploitGen của bài báo; các khác biệt huấn luyện (dùng `microsoft/codebert-base` thay vì FG-CodeBERT, thiếu DAPT/TAPT/two-stage) có thể góp phần giải thích nhưng chưa được ablation riêng từng yếu tố. Nhóm cũng bổ sung RQ2 ở mức kiểm tra cú pháp tự động (self 93,87% Python / 92,79% Assembly; strict 76,80% / 69,84%, không human review và không đánh giá ngữ nghĩa) và RQ3 ở mức phân tích mô tả (tương quan Spearman đều âm, từ −0,439 đến −0,683, nhưng nhóm dài rất ít mẫu). Kiểm định Wilcoxon RQ1 theo Table 6 đạt 17/18 test chính p < 0,05 sau Holm và p-value cả ba độ đo khớp Table 6; ngoại lệ là Assembly–CodeGPT_Adapted–EM p = 0,0527 (paper ghi 0,05). Hai, giới hạn của phương pháp nằm ở độ dài dữ liệu và ngữ cảnh: PoC CVE mới dài gấp khoảng 46 lần về token và vượt ngưỡng 64 token nên mô hình thất bại zero-shot. Ba, giá trị của đồ án nằm ở hệ sinh thái đi kèm: bộ CVE 2024–2026, validator hai lớp, benchmark LLM (DeepSeek vượt cả bốn chỉ số trên Python-50, cả hai EM = 0 trên CVE dài) và demo Streamlit sáu tab. Nhóm xin cảm ơn và sẵn sàng nhận câu hỏi.”

## 3. Ngân hàng Q&A (câu hỏi thường gặp & câu trả lời gợi ý)

### Q1. Số liệu Python của nhóm là 82,06 BLEU-4 / 70,69 ROUGE-W / 54,67 EM — thấp hơn paper và trước đây nhóm từng báo 30,01? Vì sao thay đổi?
**A:** Con số 30,01 / 60,53 / 36,27 cũ là kết quả khi `clean_code_python` rơi vào nhánh fallback do `code_tokenize` 0.2.1 không tương thích `tree_sitter` 0.26.0 (hàm bắt Exception và trả về chuỗi thô đã mutate dấu nháy). Nhóm đã pin đúng bộ `tree-sitter==0.21.3` + `code_tokenize==0.2.1` + grammar `tree-sitter-python v0.21.0` bằng `setup_tokenizer.py`, sửa fallback để giữ nguyên chuỗi gốc, thêm `--clean_pred` và đếm `TokenizeFail` (còn 22/375 dòng không parse được, được ghi rõ). Kết quả đúng theo protocol Paper Table 4 là 82,06 / 70,69 / 54,67. Mô hình xếp thứ tư ở cả ba độ đo, sau ExploitGen của paper (91,27 / 75,68 / 70,93), CodeBERT (87,93 / 72,79 / 59,47) và CodeGPT_Adapted (86,62 / 71,52 / 62,67) — có thể liên quan tới việc nhóm dùng `microsoft/codebert-base` thay vì FG-CodeBERT, không có DAPT/TAPT/two-stage training và dùng lr 5×10⁻⁵/batch 16 thay vì 4×10⁻⁵/batch 32 (chưa ablation riêng từng yếu tố). Về provenance: 7 dòng baseline được tính lại từ `post_result` của tác giả với reference `test.csv` cột `raw_code`; cả ba độ đo khớp Paper Table 4 ở mức làm tròn (riêng dòng CodeGPT lệch nhỏ). Nhóm cũng đã kiểm tra rò rỉ token decanonicalize trước đó: 0 token chỉ có trong mã tham chiếu.

### Q2. Vì sao nhóm chưa tái hiện RQ4–RQ6? RQ2–RQ3 đã làm đến đâu? Có phải né phần khó?
**A:** Bài báo đặt ra **sáu** câu hỏi RQ1–RQ6, không phải ba. Nhóm tái hiện đầy đủ RQ1; RQ2 đã làm **phần tự động** (chỉ kiểm tra cú pháp, không human review, không đánh giá ngữ nghĩa): self đạt 93,87% Python / 92,79% Assembly (fragment-tolerant; strict 76,80% / 69,84%), xem Mục 3.6; RQ3 đã làm ở mức **phân tích mô tả** in-domain: ROUGE-W theo bucket độ dài NL/mã và tương quan Spearman đều âm (ExploitGen từ −0,439 đến −0,683), nhưng nhóm dài chỉ có 2/1/0/16 mẫu vượt ngưỡng nên chỉ mang tính mô tả, xem Mục 3.7. Phần chưa làm là RQ4 (ablation định dạng đầu vào Raw/Temp/Dual), RQ5 (semantic attention/fusion), RQ6 (adaptive pretraining/two-stage) và phần **ngữ nghĩa** của RQ2. Lý do kỹ thuật: `train_exploitgen.py` cố định `layer_attention=True, fusion=True, l2_norm=True`, chưa có cờ chọn định dạng đầu vào; `model.py` viết cứng residual (`encoder_output = raw_source_outputs + encoder_output`). Về ngân sách: RQ4 ước 4–6,5 giờ GPU, RQ5 ước 12–20 giờ GPU cho 3 biến thể × 2 ngôn ngữ (tổng ≥16–26 giờ), cộng RQ6 pretraining quy mô lớn (FG-CodeBERT/DAPT/TAPT + two-stage), vượt khung thời gian; phần ngữ nghĩa RQ2 cần đánh giá thủ công hoặc thực thi trong sandbox nên nhóm chưa làm. Nhóm ghi nhận đây là phần chưa hoàn thành, đã phác thảo quy trình sửa trong Mục 3.8.

### Q3. Vì sao 6 mô hình baseline không được nhóm huấn luyện lại cho công bằng?
**A:** Đúng là hạn chế. Bộ dữ liệu, từ vựng và quy trình đánh giá giống bài báo; nhóm dùng `post_result/` của tác giả cho 7 dòng (6 baseline + ExploitGen của bài báo), còn mô hình nhóm tự huấn luyện được chấm bằng cùng script. So sánh này mang tính tham khảo có kiểm soát, không phải tái huấn luyện độc lập hoàn toàn. Nhóm nêu rõ ở Chương 6; nếu có thêm GPU, việc huấn luyện lại baseline sẽ làm đối chiếu chặt hơn.

### Q4. EM token và EM pipeline khác nhau — con số nào là chính thức?
**A:** Trong bảng RQ1, bảng dùng EM theo pipeline (54,67% Python; 55,08% Assembly) để nhất quán với cách `metrics_rq1.py` chấm các baseline. Nhóm đã sửa xung đột tokenizer bằng cách pin `tree-sitter==0.21.3` + `code_tokenize==0.2.1` + grammar `tree-sitter-python v0.21.0`; còn 22/375 snippet Python không parse được nên giữ nguyên chuỗi gốc (`TokenizeFail = 22`, không fallback âm thầm). Chênh lệch EM pipeline và EM token (55,20% Python, 55,41% Assembly) chỉ còn đúng 2 mẫu Python; nhóm báo cáo cả hai và ghi rõ nguồn gốc.

### Q5. Bộ CVE mới 30 mẫu lấy ở đâu? Có đúng là “mới” không?
**A:** Từ Exploit-DB (`files_exploits.csv`, lưu cache tạm), lọc tệp Python có mã CVE và ngày công bố ≥ 2024-01-01, sau đó phân theo năm CVE-ID. Nhóm chọn 15 mẫu 2026, 10 mẫu 2025, 5 mẫu 2024 — tức 25/30 là 2025–2026, bỏ hẳn 2023. Ngày công bố PoC trên Exploit-DB từ 30-04-2026 đến 11-11-2026. Mỗi mẫu có tệp PoC gốc, tiêu đề/mô tả CVE truy vấn từ CVE Services API (`cveawg.mitre.org`), và mã canonical do `OurCanonical` sinh ra: 30/30 thành công, roundtrip similarity trung bình 0,9776. Toàn bộ tái lập bằng `collect_cve.py`.

### Q6. ExploitGen thất bại trên CVE mới (EM = 0) — phải chăng phương pháp vô dụng?
**A:** Không phải vô dụng, mà là giới hạn miền áp dụng. Mô hình được huấn luyện trên snippet ngắn (median 37 ký tự) với ngân sách 64 token; PoC CVE thật dài gấp ~46 lần về token (512 so với 11 token trung vị; mã trung vị 5.988 ký tự), 100% vượt 64 token. Ngoài ra cấu trúc PoC hiện đại dùng thư viện đa dạng, khác xa phân phối huấn luyện. Kết quả EM = 0 vừa là bằng chứng giới hạn vừa là lý do tồn tại của benchmark OOD: nó chỉ ra chính xác hướng cần cải thiện (mở rộng ngữ cảnh, dữ liệu dài, hybrid LLM–template–validator). Nhóm cũng không tô hồng: báo cáo ghi rõ thất bại này.

### Q7. LLM benchmark dùng “subagent DeepSeek” — có phải chỉ là một chatbot wrapper, thiết kế có công bằng không?
**A:** Thiết kế: zero-shot, 1 lượt, không tool, không few-shot, trên hai tập cố định: 30 CVE và 50 mẫu Python (seed 42). Prompt được lưu nguyên văn dạng JSONL trong `result/llm_bench/`; cách trích code và chấm điểm dùng chung hàm metric với RQ1 (reference `test.csv` cột `raw_code`, prediction đưa qua `clean_code` trước khi chấm; syntax-valid tính trên mã gốc). Hạn chế được nêu rõ: chỉ một LLM, tập Python-50 chỉ chiếm 13,3% tập test, và LLM có nguy cơ nhiễm dữ liệu tiền huấn luyện (ExploitGen/CodeXGLUE/Exploit-DB đều công khai). Kết quả trên Python-50: DeepSeek vượt ExploitGen ở **cả bốn chỉ số** — BLEU-4 90,14 vs 77,64; ROUGE-W 70,44 vs 66,29; EM 58,00 vs 36,00; syntax-valid 80,0% vs 76,0%. Trên CVE dài cả hai đều EM = 0 (DeepSeek BLEU-4 6,64 / ROUGE-W 1,85; ExploitGen 0,00 / 0,11). Vì vậy nhóm báo cáo trung thực rằng DeepSeek nhỉnh hơn trên cả bốn chỉ số ở Python-50, đồng thời nêu rõ giới hạn cỡ mẫu nhỏ và nguy cơ contamination.

### Q8. LLM đạt syntax-valid 100% nhưng EM = 0 trên CVE; vậy LLM cũng kém?
**A:** Trên PoC CVE dài, cả hai mô hình đều không tái tạo đúng khớp bề mặt (EM = 0; ExploitGen 0,00/0,11, DeepSeek 6,64/1,85 BLEU-4/ROUGE-W). Khác biệt là LLM sinh script hoàn chỉnh hơn (trung bình 1.234,8 ký tự, 30/30 syntax-valid) còn ExploitGen bị cắt ở 64 token và chỉ 40% syntax-valid. Khi chấm DeepSeek trên CVE, tokenizer fallback ở 22/30 reference và 7/30 prediction (giữ nguyên chuỗi gốc) — nhóm ghi rõ trong báo cáo. Điều này cũng cho thấy hạn chế của BLEU/ROUGE/EM cho mã dài: các metric này gần như bằng 0 với mọi hệ, nên cần thêm syntax-valid, thực thi sandbox và đánh giá ngữ nghĩa tự động (không cần human review) — là hướng phát triển nhóm đề xuất.

### Q9. Validator Assembly chỉ 56,07% hợp lệ — tại sao thấp thế?
**A:** Đầu ra của mô hình trên Assembly là các fragment chưa hoàn chỉnh, còn chứa literal `\n` và placeholder `varN` chưa được decanonicalize. NASM từ chối vì cấu trúc chưa phải chương trình hoàn chỉnh hơn là do mô hình bịa lệnh sai hoàn toàn. Nhóm dùng fallback heuristic khi thiếu NASM và nêu rõ con số này chỉ dùng để lọc/cảnh báo chứ không kết luận đơn lẻ. Python thì 23,2% mã không `ast.parse` được — một tín hiệu chất lượng có ý nghĩa hơn. Cần phân biệt hai bộ số: 56,07% (171/305) và 76,8% (288/375) là của `validator.py` **strict/raw** (không chuẩn hóa literal `\n`, không bọc fragment); còn checker fragment-tolerant của RQ2 (`rq2_syntax.py`) cho self 92,79% / 93,87% (strict tương ứng 69,84% / 76,80%). Hai bộ số đo hai mức độ khác nhau, đều được ghi rõ trong báo cáo Chương 3 và 4.

### Q10. Demo có thực sự chạy không hay chỉ mock?
**A:** Chạy thật trên CPU. Nhóm đã sửa ba chỗ hard-code CUDA trong `model.py`, nạp checkpoint thật (mỗi file 1,17 GiB, tải theo hướng dẫn trong README vì không commit lên GitHub) và gọi `OurCanonical` thật. Smoke test: Assembly mẫu 0 sinh ra `_start :`; Python mẫu 0 sinh ra `bad_chars = '\x0a\x00\x0d'` đúng ground truth. AppTest Streamlit: 6 tab, 5 bảng, 0 exception. Tab Slot Map gọi OurCanonical trực tiếp, không dùng regex mô phỏng như file demo cũ; các số liệu hiển thị đều đọc từ tệp kết quả trong `result/`.

### Q11. Vì sao `demo_exploitgen.py` cũ bị thay? Có phải bạn xóa code của tác giả không?
**A:** Không xóa. File cũ được đổi tên thành `demo_legacy_exploitgen.py` (`git mv`, vẫn giữ nguyên lịch sử), đánh dấu DEPRECATED trong docstring và README vì nó tự mô phỏng slot map bằng regex/dict viết tay và in sẵn kết luận Wilcoxon `p < 0.001` khi thiếu scipy — không phù hợp để trình bày học thuật. File mới `app.py` dùng `utils/OurCanonical.py` thật, hiển thị cảnh báo nếu canonicalization fallback và chỉ hiển thị số liệu có nguồn; kiểm định Wilcoxon đã được chạy bằng `wilcoxon_rq1.py` (Mục 3.3, Bảng 3.6). Các phát hiện kỹ thuật khi tái lập ghi ở Bảng 3.9.

### Q12. Điểm mới của đồ án so với bài báo là gì? (không phải copy paper?)
**A:** Bài báo có sáu câu hỏi RQ1–RQ6. Đồ án tái hiện đầy đủ RQ1 có kiểm chứng (tái lập số liệu, bổ sung cột mô hình tự huấn luyện, phân tích lỗi chi tiết và chạy lại kiểm định Wilcoxon Table 6 với 17/18 test chính đạt p < 0,05 sau Holm), hoàn thành RQ2 ở mức kiểm tra cú pháp tự động (không human review) và RQ3 ở mức phân tích mô tả in-domain, và đóng góp bốn phần ngoài phạm vi bài báo: (1) bộ 30 CVE 2024–2026 có quy trình thu thập tự động, dữ liệu nguồn rõ ràng và đánh giá domain shift/zero-shot; (2) benchmark LLM zero-shot đầu tiên cho bài toán trong phạm vi đồ án; (3) validator hai lớp dùng lại được cho Python/Assembly; (4) ứng dụng Streamlit 6 tab chạy CPU. Nhóm không nhận thuật toán hay dữ liệu gốc là của mình.

### Q13. Bạn dùng công cụ AI hỗ trợ không? Tuyên bố liêm chính thế nào?
**A:** Nhóm có sử dụng công cụ AI trong học tập (như hỗ trợ viết mã, rà soát) và công bố rõ trong báo cáo: phần tái hiện, huấn luyện, đánh giá do nhóm thực hiện; LLM DeepSeek V4.1 Flash được dùng như mô hình baseline (Hướng B1) chứ không phải tác giả của báo cáo. Mọi con số đều có tệp nguồn trong `result/` và lệnh tái lập ở Phụ lục A; bài báo gốc và repo gốc được trích dẫn đầy đủ.

### Q14. Nhóm có chạy lại kiểm định Wilcoxon của bài báo (Table 6) không?
**A:** Có. Bài báo dùng Wilcoxon signed-rank paired ngay trong RQ1 (Table 6) để so ExploitGen với ba baseline CodeGPT-Adapted, CodeBERT và Transformer trên cả ba độ đo (18 test cho hai ngôn ngữ). `Wilcoxon.py` gốc chỉ phủ hai baseline (CodeGPT-Adapted, CodeBERT) và chỉ ROUGE-W/EM, nên nhóm viết `wilcoxon_rq1.py` dùng đúng pipeline `metrics_rq1.py` (reference `test.csv` `raw_code`; baseline từ `post_result`; BLEU-4 cấp câu bằng NLTK `sentence_bleu` trên chuỗi ký tự, smoothing method1 — cùng protocol Paper Table 4; ROUGE-W/EM bằng `evaluate_single`; `scipy.stats.wilcoxon` hai phía, hiệu chỉnh Holm–Bonferroni cho 18 test chính và 18 test bổ sung cho self). Kết quả: **17/18 test chính đạt p < 0,05 sau Holm**; ngoại lệ duy nhất là Assembly–CodeGPT_Adapted–EM, p = 0,0527 (Paper Table 6 ghi 0,05). P-value cả ba độ đo khớp Table 6 ở mức làm tròn (ví dụ Python–CodeGPT_Adapted BLEU-4/ROUGE-W/EM 1,80e−5 / 2,68e−5 / 4,11e−4 so với paper 1,84e−5 / 2,68e−5 / 4,11e−4; Python–CodeBERT và Transformer khớp tuyệt đối; Assembly–Transformer lệch nhẹ do ties/scipy). Với self, sau Holm khác biệt có ý nghĩa so với Transformer ở cả ba độ đo và cả hai ngôn ngữ, thêm Python–CodeBERT BLEU-4 (self thấp hơn: 82,06 vs 87,93; p Holm = 0,040); các ô còn lại không đạt Holm nên chưa đủ khẳng định self hơn CodeBERT/CodeGPT_Adapted. Chi tiết ở Mục 3.3, Bảng 3.6 và `result/wilcoxon_rq1.{csv,md}`.

### Q15. Nếu thầy cho thêm thời gian, ưu tiên việc gì nhất?
**A:** Ưu tiên 1 là hoàn thiện RQ4–RQ6 bằng cách thêm cờ chọn định dạng đầu vào và cờ ablation (`--input_format`, `--no_attention`, `--no_fusion`, `--no_l2_norm`) vào `train_exploitgen.py`/`model.py`, chạy thêm APT/TST cho RQ6; ước ≥16–26 giờ GPU cho riêng RQ4–RQ5. Ưu tiên 2 là mở rộng RQ3 với nhiều mẫu dài hơn (hoặc giữ phân tích domain shift CVE) và mở rộng RQ2 sang đánh giá ngữ nghĩa/thực thi tự động trong sandbox (không cần human review). Ưu tiên 3 là mở rộng ngữ cảnh lên 256–512 token, huấn luyện thêm trên PoC CVE dài để giảm domain shift, và bổ sung CodeBLEU/thực thi sandbox.

### Q16. Vì sao mô hình tự huấn luyện thấp hơn ExploitGen trong bài báo?
**A:** Nhóm dùng `microsoft/codebert-base` thay vì FG-CodeBERT đã tiền huấn luyện thêm trên mã, không có DAPT/TAPT, không huấn luyện hai giai đoạn như bài báo, và dùng learning rate 5×10⁻⁵ / batch size 16 thay vì 4×10⁻⁵ / batch 32; ngoài ra chỉ train một lần trên Colab T4 với early-stop sau 3 lần eval. Các khác biệt này có thể góp phần giải thích việc checkpoint self thấp hơn paper trên cả ba độ đo ở cả hai ngôn ngữ (Assembly xếp thứ hai BLEU/ROUGE, thứ ba EM; Python xếp thứ tư cả ba độ đo), nhưng nhóm chưa chạy ablation riêng từng yếu tố nên không khẳng định nhân quả. Baseline trong bảng được nhóm tính lại từ `post_result` của tác giả với reference `test.csv` `raw_code` theo đúng protocol Paper Table 4: cả ba độ đo BLEU-4/ROUGE-W/EM khớp Table 4 ở mức làm tròn (riêng dòng CodeGPT lệch nhỏ), nên chênh lệch chủ yếu đến từ checkpoint chứ không phải lỗi metric.

### Q17. Ưu và nhược điểm của phương pháp ExploitGen là gì?
**A:** **Ưu điểm:** canonicalization + slot map thu hẹp không gian sinh mã (mô hình chỉ sinh `varN`, literal/định danh khôi phục sau); hai encoder CodeBERT + semantic attention đa lớp + fusion + residual khai thác cả mô tả gốc và mô tả template; hiệu quả trên snippet ngắn in-domain và mô hình gọn, chạy được trên CPU sau khi sửa lỗi CUDA. **Nhược điểm:** phụ thuộc chất lượng canonicalize/decanonicalize và slot map; giới hạn 64 token và dữ liệu snippet ngắn nên thất bại trên PoC CVE dài (EM = 0, syntax-valid 40% trên bộ CVE mới); kiến trúc nhiều thành phần, residual hard-code nên khó ablation; BLEU/ROUGE/EM không đo thực thi; so với LLM zero-shot hiện đại kém linh hoạt về độ dài và miền. Báo cáo phân tích chi tiết ở Mục 2.6.

### Q18. RQ2 và RQ3 được làm cụ thể thế nào, vì sao không cần human review?
**A:** RQ2 chỉ làm phần tự động bằng `rq2_syntax.py`: Python dùng `ast.parse`, nếu là fragment phụ thuộc ngữ cảnh (`break`/`continue`/`return`/`await` hoặc header khối chưa có thân) thì bọc trong hàm async + vòng lặp giả định và bổ sung `pass` rồi parse lại (fragment-tolerant); Assembly chuẩn hóa literal `\n` rồi gọi `nasm -f bin`, chấp nhận lỗi `symbol ... not defined` ở mức fragment. Kết quả self: 93,87% Python / 92,79% Assembly (strict/raw: 76,80% / 69,84%); reference 99,47% / 98,69%. Đây không phải human review và không đo ngữ nghĩa, cũng không so trực tiếp Fig. 9 của bài báo; đây là metric yếu (Seq2Seq Python syntax 94,13% nhưng BLEU-4 chỉ 69,92). RQ3 dùng `rq3_length.py` tính ROUGE-W từng mẫu bằng đúng `utils.eval.evaluate_single`, chia bucket 10 token và tính Spearman: ExploitGen âm ở cả bốn trục (PY NL −0,439; PY mã −0,683; ASM NL −0,472; ASM mã −0,657), nhất quán xu hướng bài báo; nhưng số mẫu vượt ngưỡng rất ít (2/1/0/16) nên nhóm chỉ kết luận mô tả. Cả hai script chạy CPU, không cần GPU hay người review.

## 4. Mẹo trình bày & xử lý tình huống
- **Không đọc slide:** mỗi slide chỉ nêu 1–2 ý, phần chi tiết nằm trong notes và báo cáo.
- **Khi bị hỏi khó về số liệu:** trả lời theo công thức “số liệu — nguồn tệp — tái lập bằng lệnh — hạn chế đã công bố”; mở Phụ lục A của báo cáo nếu cần.
- **Nếu chưa biết câu trả lời:** “Đây là câu hỏi nhóm chưa có dữ liệu; nhóm xin ghi nhận và trả lời trong báo cáo chỉnh sửa” — không đoán.
- **Demo:** chuẩn bị sẵn 2 terminal: (1) `..\.venv\Scripts\streamlit.exe run app.py` trong `ExploitGen/`, (2) `..\.venv\Scripts\python.exe app.py --smoke python 0 --beam_size 2` dự phòng nếu Streamlit lỗi thời gian.
- **Thời lượng:** nếu trễ giờ, gộp slide 10 và 18 (nhấn mạnh bảng, bỏ đọc biểu đồ).
