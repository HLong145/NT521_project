# Kịch bản thuyết trình & Ngân hàng Q&A — Nhóm 04 (NT521)

> Thời lượng đề xuất: **10–12 phút trình bày + 5–8 phút Q&A**.
> File slide: `NT521_Nhom04_Slide.pptx` (19 slide). Báo cáo đầy đủ: `NT521_Nhom04_BaoCao.pdf` (39 trang).

## 1. Phân bổ thời gian

| Slide | Nội dung | Thời lượng gợi ý |
|---|---|---|
| 1 | Mở đầu, giới thiệu nhóm | 0:30 |
| 2 | Đặt vấn đề (mô tả gần, mã khai thác xa) | 0:45 |
| 3 | Phương pháp canonicalization (ví dụ + Fig. 3 từ bài báo) | 1:15 |
| 4 | Kiến trúc tổng quan — Fig. 2 trích từ bài báo | 1:00 |
| 5 | Kiến trúc chi tiết — Fig. 5 trích từ bài báo | 1:00 |
| 6 | Thiết kế thực nghiệm & phạm vi (RQ1 tái hiện; RQ2/RQ3 chưa làm) | 0:45 |
| 7–9 | Kết quả RQ1 (Assembly, Python, độ tin cậy) | 2:15 |
| 10–11 | Phân tích lỗi & phát hiện kỹ thuật khi tái lập | 1:15 |
| 12 | Divider Phần hai — ba hướng mở rộng | 0:15 |
| 13–14 | Hướng A: bộ CVE 2024–2026, domain shift, zero-shot | 1:30 |
| 15 | Hướng B1: LLM benchmark DeepSeek V4.1 Flash | 1:00 |
| 16 | Hướng B2: Validator cú pháp + sandbox | 0:45 |
| 17 | Demo Streamlit 6 tab (có thể chiếu trực tiếp nếu thời gian cho phép) | 0:45 |
| 18 | Hạn chế & hướng phát triển | 0:45 |
| 19 | Kết luận & mời Q&A | 0:30 |

> Ghi chú: mỗi slide đã có speaker notes tương ứng trong file PPTX (chế độ Notes Page / trình bày Presenter View).
> Slide 3 dùng ví dụ canonicalization và Fig. 3 (token hóa Assembly) trích từ bài báo; slide 4–5 dùng nguyên Fig. 2 và Fig. 5 trích từ PDF bài báo gốc (Yang et al., JSS 197, 2023).

## 2. Mở đầu & kết thúc (câu mẫu)

**Mở đầu (slide 1):**
“Kính chào thầy Phan Thế Duy và các bạn. Nhóm 04 gồm bốn thành viên: Nguyễn Hoàng Long, Lâm Tú Lan, Nguyễn Lê Thành Nam và Dương Phạm Trần Nguyên. Hôm nay nhóm trình bày việc tái hiện và mở rộng phương pháp ExploitGen — sinh mã khai thác dựa trên CodeBERT với template augmentation, công bố trên Journal of Systems and Software năm 2023. Trình bày gồm: kết quả tái hiện RQ1 có kiểm chứng, phân tích lỗi, bốn phần mở rộng ở Tiêu chí 4 và bản demo chạy trên CPU. Nhóm cũng nêu thẳng những phần chưa làm được.”

**Kết thúc (slide 19):**
“Ba thông điệp nhóm muốn gửi lại: một, RQ1 đã tái hiện có kiểm chứng với số liệu tái lập chính xác — Assembly xếp thứ hai BLEU/ROUGE nhưng thứ ba EM, Python đứng đầu BLEU/ROUGE và thứ hai EM. Hai, giới hạn của phương pháp nằm ở độ dài dữ liệu và ngữ cảnh: PoC CVE mới dài gấp khoảng 45 lần và vượt ngưỡng 64 token nên mô hình thất bại zero-shot. Ba, giá trị của đồ án nằm ở hệ sinh thái đi kèm: bộ CVE 2024–2026, validator hai lớp, benchmark LLM và demo Streamlit sáu tab. Nhóm xin cảm ơn và sẵn sàng nhận câu hỏi.”

## 3. Ngân hàng Q&A (câu hỏi thường gặp & câu trả lời gợi ý)

### Q1. Số liệu của nhóm trên Python (BLEU 30,01) còn cao hơn ExploitGen của bài báo (19,82) — có phải làm sai hay rò rỉ nhãn không?
**A:** Nhóm đã kiểm tra cụ thể. Số liệu chạy lại từ `metrics_rq1.py` trên `test_hyp_decanon.csv` cho kết quả trùng khớp tuyệt đối với tệp đã lưu. Mức BLEU tăng chủ yếu do bước decanonicalize khôi phục lại literal và tên biến vốn có trong mô tả tự nhiên. Để kiểm tra rò rỉ, nhóm thống kê token được decanonicalize thêm vào: Assembly 938/938 (100%) và Python 276/435 (63,4%) đều xuất hiện trong `raw_nl`; số token chỉ có ở mã tham chiếu mà không có trong mô tả là **0**. Tuy nhiên EM Python không tăng tương ứng (36,27%), chứng tỏ cấu trúc mã vẫn còn lỗi — tức là tăng BLEU không kéo theo “đúng hoàn toàn”. Nhóm cũng ghi rõ trong báo cáo rằng 7 cột baseline là số liệu tác giả công bố, không phải nhóm huấn luyện lại.

### Q2. Vì sao nhóm không tái hiện RQ2 và RQ3? Có phải né phần khó?
**A:** Đây là quyết định phạm vi được ghi rõ trong báo cáo và kế hoạch, không phải làm xong rồi bỏ. Có hai lý do kỹ thuật: (i) `train_exploitgen.py` cố định `layer_attention=True, fusion=True, l2_norm=True`, chưa có cờ cho dữ liệu không template hay biến thể canonicalize; (ii) `model.py` viết cứng residual (`encoder_output = raw_source_outputs + encoder_output`) nên không tạo được biến thể w/o Residual nếu không sửa mã. Về ngân sách: RQ2 ước 4–6,5 giờ GPU, RQ3 ước 12–20 giờ GPU cho 3 biến thể × 2 ngôn ngữ — tổng 16–26 giờ, vượt khung thời gian. Nhóm ghi nhận đây là phần chưa hoàn thành, đã phác thảo quy trình sửa (cờ `--no_*`) trong Mục 3.6.

### Q3. Vì sao 6 mô hình baseline không được nhóm huấn luyện lại cho công bằng?
**A:** Đúng là hạn chế. Bộ dữ liệu, từ vựng và quy trình đánh giá giống bài báo; nhóm dùng `post_result/` của tác giả cho 7 mô hình, còn mô hình nhóm tự huấn luyện được chấm bằng cùng script. So sánh này mang tính tham khảo có kiểm soát, không phải tái huấn luyện độc lập hoàn toàn. Nhóm nêu rõ ở Chương 6; nếu có thêm GPU, việc huấn luyện lại baseline sẽ làm đối chiếu chặt hơn.

### Q4. EM token và EM pipeline khác nhau — con số nào là chính thức?
**A:** Trong bảng RQ1, bảng dùng EM theo pipeline (36,27% Python; 55,08% Assembly) để nhất quán với cách `metrics_rq1.py` chấm các baseline. Tuy nhiên nhóm phát hiện `code_tokenize` 0.2.1 không tương thích `tree_sitter` 0.26.0 nên `clean_code_python` rơi vào nhánh fallback chuỗi thô (chỉ chuẩn hóa dấu nháy). Hệ quả là EM pipeline phạt cả khác biệt khoảng trắng; khi so theo token, Python đạt 55,20% và Assembly 55,41%. Nhóm báo cáo cả hai con số và ghi rõ nguyên nhân — không che giấu việc môi trường tokenizer lệch phiên bản.

### Q5. Bộ CVE mới 30 mẫu lấy ở đâu? Có đúng là “mới” không?
**A:** Từ Exploit-DB (`files_exploits.csv`, lưu cache tạm), lọc tệp Python có mã CVE và ngày công bố ≥ 2024-01-01, sau đó phân theo năm CVE-ID. Nhóm chọn 15 mẫu 2026, 10 mẫu 2025, 5 mẫu 2024 — tức 25/30 là 2025–2026, bỏ hẳn 2023. Ngày công bố PoC trên Exploit-DB từ 30-04-2026 đến 11-11-2026. Mỗi mẫu có tệp PoC gốc, tiêu đề/mô tả CVE truy vấn từ CVE Services API (`cveawg.mitre.org`), và mã canonical do `OurCanonical` sinh ra: 30/30 thành công, roundtrip similarity trung bình 0,9776. Toàn bộ tái lập bằng `collect_cve.py`.

### Q6. ExploitGen thất bại trên CVE mới (EM = 0) — phải chăng phương pháp vô dụng?
**A:** Không phải vô dụng, mà là giới hạn miền áp dụng. Mô hình được huấn luyện trên snippet ngắn (median 37 ký tự) với ngân sách 64 token; PoC CVE thật dài gấp ~45 lần (median 5.988 ký tự), 100% vượt 64 token. Ngoài ra cấu trúc PoC hiện đại dùng thư viện đa dạng, khác xa phân phối huấn luyện. Kết quả EM = 0 vừa là bằng chứng giới hạn vừa là lý do tồn tại của benchmark OOD: nó chỉ ra chính xác hướng cần cải thiện (mở rộng ngữ cảnh, dữ liệu dài, hybrid LLM–template–validator). Nhóm cũng không tô hồng: báo cáo ghi rõ thất bại này.

### Q7. LLM benchmark dùng “subagent DeepSeek” — có phải chỉ là một chatbot wrapper, thiết kế có công bằng không?
**A:** Thiết kế: zero-shot, 1 lượt, không tool, không few-shot, trên hai tập cố định: 30 CVE và 50 mẫu Python (seed 42). Prompt được lưu nguyên văn dạng JSONL trong `result/llm_bench/`; cách trích code và chấm điểm dùng chung hàm metric với RQ1. Hạn chế được nêu rõ: chỉ một LLM, tập Python-50 chỉ chiếm 13,3% tập test, và LLM có nguy cơ nhiễm dữ liệu tiền huấn luyện (ExploitGen/CodeXGLUE/Exploit-DB đều công khai). Vì vậy nhóm không kết luận “LLM giỏi hơn ExploitGen” nói chung, mà chỉ ghi nhận trên 50 mẫu in-domain, zero-shot, LLM cho số điểm cao hơn — còn trên CVE dài cả hai đều thất bại.

### Q8. LLM đạt syntax-valid 76,7% nhưng EM = 0 trên CVE; vậy LLM cũng kém?
**A:** Trên PoC CVE dài, cả hai mô hình đều không tái tạo đúng khớp bề mặt (EM = 0, BLEU ≤ 0,05). Khác biệt là LLM sinh script hoàn chỉnh hơn (trung bình 1.236 ký tự, 76,7% syntax-valid) còn ExploitGen bị cắt ở 64 token và chỉ 40% syntax-valid. Điều này cũng cho thấy hạn chế của BLEU/ROUGE/EM cho mã dài: các metric này gần như bằng 0 với mọi hệ, nên cần thêm syntax-valid, thực thi sandbox và human evaluation — là hướng phát triển nhóm đề xuất.

### Q9. Validator Assembly chỉ 56,07% hợp lệ — tại sao thấp thế?
**A:** Đầu ra của mô hình trên Assembly là các fragment chưa hoàn chỉnh, còn chứa literal `\n` và placeholder `varN` chưa được decanonicalize. NASM từ chối vì cấu trúc chưa phải chương trình hoàn chỉnh hơn là do mô hình bịa lệnh sai hoàn toàn. Nhóm dùng fallback heuristic khi thiếu NASM và nêu rõ con số này chỉ dùng để lọc/cảnh báo chứ không kết luận đơn lẻ. Python thì 23,2% mã không `ast.parse` được — một tín hiệu chất lượng có ý nghĩa hơn.

### Q10. Demo có thực sự chạy không hay chỉ mock?
**A:** Chạy thật trên CPU. Nhóm đã sửa ba chỗ hard-code CUDA trong `model.py`, nạp checkpoint thật (mỗi file 1,17 GiB) và gọi `OurCanonical` thật. Smoke test: Assembly mẫu 0 sinh ra `_start :`; Python mẫu 0 sinh ra `bad_chars = '\x0a\x00\x0d'` đúng ground truth. AppTest Streamlit: 6 tab, 5 bảng, 0 exception. Tab Slot Map gọi OurCanonical trực tiếp, không dùng regex mô phỏng như file demo cũ; các số liệu hiển thị đều đọc từ tệp kết quả trong `result/`.

### Q11. Vì sao `demo_exploitgen.py` cũ bị thay? Có phải bạn xóa code của tác giả không?
**A:** Không xóa. File `demo_exploitgen.py` cũ vẫn còn, nhưng nó tự mô phỏng slot map bằng regex và in sẵn kết luận Wilcoxon `p < 0.001` khi thiếu scipy — không phù hợp để trình bày học thuật. File mới `app.py` dùng `utils/OurCanonical.py` thật và không hiển thị số liệu chưa chạy kiểm định. Báo cáo ghi rõ lý do ở Bảng 3.7.

### Q12. Điểm mới của đồ án so với bài báo là gì? (không phải copy paper?)
**A:** Bài báo có ba câu hỏi RQ1–RQ3. Đồ án tái hiện RQ1 có kiểm chứng (tái lập số liệu, bổ sung cột mô hình tự huấn luyện và phân tích lỗi chi tiết) và đóng góp bốn phần ngoài phạm vi bài báo: (1) bộ 30 CVE 2024–2026 có quy trình thu thập tự động, dữ liệu nguồn rõ ràng và đánh giá domain shift/zero-shot; (2) benchmark LLM zero-shot đầu tiên cho bài toán trong phạm vi đồ án; (3) validator hai lớp dùng lại được cho Python/Assembly; (4) ứng dụng Streamlit 6 tab chạy CPU. Nhóm không nhận thuật toán hay dữ liệu gốc là của mình.

### Q13. Bạn dùng công cụ AI hỗ trợ không? Tuyên bố liêm chính thế nào?
**A:** Nhóm có sử dụng công cụ AI trong học tập (như hỗ trợ viết mã, rà soát) và công bố rõ trong báo cáo: phần tái hiện, huấn luyện, đánh giá do nhóm thực hiện; LLM DeepSeek V4.1 Flash được dùng như mô hình baseline (Hướng B1) chứ không phải tác giả của báo cáo. Mọi con số đều có tệp nguồn trong `result/` và lệnh tái lập ở Phụ lục A; bài báo gốc và repo gốc được trích dẫn đầy đủ.

### Q14. Vì sao không dùng Wilcoxon cho RQ1?
**A:** Wilcoxon được bài báo đặt ra cho RQ3 (so sánh các biến thể ablation trên cùng mẫu). Vì nhóm không chạy RQ2/RQ3 nên không có cặp prediction mới để kiểm định. `Wilcoxon.py` gốc chỉ chạy trên `raw_result/` của tác giả; nhóm không hiển thị kết quả Wilcoxon trong báo cáo/demo để tránh số liệu chưa kiểm chứng.

### Q15. Nếu thầy cho thêm thời gian, ưu tiên việc gì nhất?
**A:** Ưu tiên 1 là hoàn thiện RQ2/RQ3 bằng cách thêm cờ ablation vào `train_exploitgen.py` và sửa residual hard-code; ước 16–26 giờ GPU. Ưu tiên 2 là mở rộng ngữ cảnh lên 256–512 token và huấn luyện thêm trên PoC CVE dài để giảm domain shift. Ưu tiên 3 là bổ sung CodeBLEU, thực thi sandbox và human evaluation để đánh giá đúng chất lượng mã khai thác.

## 4. Mẹo trình bày & xử lý tình huống
- **Không đọc slide:** mỗi slide chỉ nêu 1–2 ý, phần chi tiết nằm trong notes và báo cáo.
- **Khi bị hỏi khó về số liệu:** trả lời theo công thức “số liệu — nguồn tệp — tái lập bằng lệnh — hạn chế đã công bố”; mở Phụ lục A của báo cáo nếu cần.
- **Nếu chưa biết câu trả lời:** “Đây là câu hỏi nhóm chưa có dữ liệu; nhóm xin ghi nhận và trả lời trong báo cáo chỉnh sửa” — không đoán.
- **Demo:** chuẩn bị sẵn 2 terminal: (1) `..\.venv\Scripts\streamlit.exe run app.py` trong `ExploitGen/`, (2) `..\.venv\Scripts\python.exe app.py --smoke python 0 --beam_size 2` dự phòng nếu Streamlit lỗi thời gian.
- **Thời lượng:** nếu trễ giờ, gộp slide 9 và 15 (nhấn mạnh bảng, bỏ đọc biểu đồ).
