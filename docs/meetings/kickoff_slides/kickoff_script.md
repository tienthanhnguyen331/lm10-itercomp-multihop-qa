# Kịch Bản Thuyết Minh Chi Tiết — Buổi Họp Khởi Động & Phân Công Công Việc (LM10)

> **Dùng kèm bộ slide:** `docs/meetings/kickoff_slides/kickoff_meeting.pdf` (14 slide)  
> **Biên bản họp:** `docs/meetings/2026-12-14-kickoff.md`  
> **Thời gian họp:** 20h00 Thứ Hai, ngày 14/12/2026 — **Tổng thời lượng: 30 phút** (22 phút trình bày + 8 phút trao đổi & chốt quyết định trực tiếp)  
> **Người dẫn chính:** TV1 (cùng TV3 dẫn Slide 9 về GPU/LLM)

---

## Bảng Phân Bổ Thời Gian Toàn Buổi Họp

| Slide | Tiêu đề | Người nói | Thời lượng | Mốc đồng hồ |
| :---: | :--- | :---: | :---: | :---: |
| 1 | Trang bìa & Mở đầu | TV1 | 1 phút | 20:00 – 20:01 |
| 2 | Chương trình buổi họp (30 phút) | TV1 | 1 phút | 20:01 – 20:02 |
| 3 | Tổng quan đề tài LM10 & Mục tiêu đồ án | TV1 | 2.5 phút | 20:02 – 20:04:30 |
| 4 | Kiến trúc hệ thống & Trạng thái kho mã nguồn | TV1 | 2 phút | 20:04:30 – 20:06:30 |
| 5 | Bộ dữ liệu & Thiết lập thực nghiệm chung | TV1 | 2 phút | 20:06:30 – 20:08:30 |
| 6 | Phân vai 4 thành viên (TV1–TV4) + **Chốt tên thật** | TV1 + Cả nhóm | 3.5 phút | 20:08:30 – 20:12 |
| 7 | Bản đồ sở hữu kho mã nguồn & Ma trận RACI | TV1 | 1.5 phút | 20:12 – 20:13:30 |
| 8 | Kế hoạch thực nghiệm & Phân công chạy | TV1 | 2 phút | 20:13:30 – 20:15:30 |
| 9 | Hạ tầng GPU, Chiến lược LLM & Tiết kiệm Quota | **TV3** (+ TV1) | 4 phút | 20:15:30 – 20:19:30 |
| 10 | Lộ trình triển khai 3 Sprint (14/12 – 31/12) | TV1 | 1.5 phút | 20:19:30 – 20:21 |
| 11 | Đầu việc ưu tiên 48 giờ đầu (14–15/12) | TV1 | 2 phút | 20:21 – 20:23 |
| 12 | Phân công báo cáo ACL Short Paper & Seminar | TV1 | 1.5 phút | 20:23 – 20:24:30 |
| 13 | Quy ước làm việc & 9 quyết định kỹ thuật (D1–D9) | TV1 | 1.5 phút | 20:24:30 – 20:26 |
| 14 | Chốt quyết định ngay trong buổi họp & Hỏi đáp | Cả nhóm | 4 phút | 20:26 – 20:30 |

---

## SLIDE 1 — Trang Bìa: Họp Nhóm Khởi Động & Phân Công Công Việc

- **Thời lượng:** ~1 phút (20:00 – 20:01)
- **Mục tiêu:** Tạo không khí gọn gàng, chuyên nghiệp; nhấn mạnh tin vui là khung code đã dựng sẵn và test chạy xanh (`29/29 PASS`), nên nhóm không bắt đầu từ con số 0.

### Lời thoại thuyết minh

> "Chào cả nhóm, cảm ơn mọi người đã vào họp đúng giờ tối thứ Hai 14/12. Hôm nay là buổi họp khởi động — hay còn gọi là **Kick-off Meeting** — cho đồ án cuối kỳ môn NLP của nhóm mình, mã đề tài là **LM10: Prompt Compression cho Multi-hop Question Answering**.
>
> Nhìn nhanh ở trang bìa, mọi người sẽ thấy ba điểm cốt lõi trong toàn bộ đồ án: thứ nhất là nhóm mình sẽ **tái cài đặt bài báo IterCOMP** mới công bố tại hội nghị **ACL 2026** của Yun & Kim; thứ hai là **mở rộng thử nghiệm sang tiếng Việt** trên bộ dữ liệu **ViMQA** để lấy điểm cộng theo yêu cầu môn học; và thứ ba là tự đề xuất một biến thể cải tiến mang tên **IterCOMP+**.
>
> Một tin rất tích cực trước khi vào việc là hiện tại khung mã nguồn trong thư mục `DACK-NLP` đã được dựng sẵn khá trọn vẹn, có **29 bài test tự động đã chạy đạt 100% mà không cần GPU**. Thời gian của chúng ta khá sát — hạn chót môn học là ngày **31/12**, nhóm mình đặt mục tiêu **nộp sớm ngày 30/12**, tức là chỉ có hơn hai tuần. Vì vậy buổi họp hôm nay gói gọn đúng **30 phút** để thống nhất bức tranh chung, chốt vai trò của 4 thành viên và bắt tay làm ngay trong tối nay. Mình là TV1, mình sẽ dẫn khung chính và ghi biên bản họp luôn nhé."

### Khái niệm cần nắm vững (nếu ai hỏi ngay)

- **Kick-off Meeting:** Buổi họp đầu tiên để cả nhóm đồng bộ 4 yếu tố: làm cái gì (mục tiêu), ai làm phần nào (vai trò), làm theo quy trình nào (cách phối hợp), và khi nào xong (lịch mốc).
- **ACL (Association for Computational Linguistics):** Hội nghị khoa học hàng đầu thế giới (hạng A*) về Xử lý Ngôn ngữ Tự nhiên. Bài báo gốc của đề tài LM10 là `2026.acl-long.1559` (Yun & Kim, ACL 2026).

---

## SLIDE 2 — Chương Trình Buổi Họp Khởi Động (30 Phút)

- **Thời lượng:** ~1 phút (20:01 – 20:02)
- **Mục tiêu:** Cho cả nhóm biết cấu trúc 6 phần × 5 phút và đặc biệt là **4 đầu ra bắt buộc** phải có trước khi tắt cuộc gọi lúc 20:30.

### Lời thoại thuyết minh

> "Để không bị lan man và giữ đúng 30 phút, buổi họp của mình chia thành **6 chặng nhỏ, mỗi chặng khoảng 5 phút**:
>
> - **Chặng 1:** Mình đi nhanh qua bức tranh tổng quan đề tài, khung quản lý **GRPI**, vai trò, **RACI** và bức tranh 3 sprint.
> - **Chặng 2:** Cả nhóm chốt tên thật gắn với 4 mã vai **TV1, TV2, TV3, TV4** và chốt luôn 2 cặp review chéo.
> - **Chặng 3:** Thống nhất dựng không gian làm việc chung gồm **repo GitHub**, **nhóm Zalo** và bảng **GitHub Projects** chia theo 3 Sprint `S1`–`S3`.
> - **Chặng 4:** Bạn nhận vai **TV3** sẽ tổng hợp **quota GPU** trên Kaggle hoặc Colab của từng người để nhóm chốt sơ bộ xem chạy model trực tiếp bằng **vLLM** hay phải dùng **API**.
> - **Chặng 5:** Xác nhận một tin rất thuận lợi về dữ liệu tiếng Việt — bộ **ViMQA** hiện đã mở công khai trên **Hugging Face**, không phải chờ gửi đơn xin quyền như trước nữa, bạn **TV2** có thể tải thẳng bằng script có sẵn.
> - **Chặng 6:** Hỏi đáp nhanh và chốt cứng **6 đầu việc đầu tiên trong 48 giờ tới (ngày 14 và 15/12)**.
>
> Nhìn sang hộp màu xanh bên phải, sau 30 phút này nhóm mình bắt buộc phải rời khỏi phòng họp với đúng **4 kết quả cụ thể**: chốt được tên thật TV1–TV4, có kế hoạch lập repo/Zalo/board ngay tối nay, nắm được quota GPU của từng bạn, và ai cũng rõ mốc 20h tối nay và 20h ngày mai mình cần giao cái gì. Chi tiết sâu hơn về kỹ thuật đã có sẵn trong `README.md` và `docs/decisions.md` nên trong họp mình ưu tiên quyết định và gỡ vướng nhé."

### Giải thích khái niệm xuất hiện trên slide

- **GRPI (Goals – Roles – Processes – Interpersonal):** Khung chuẩn khi khởi động một nhóm làm việc gồm 4 tầng từ trên xuống dưới: (1) *Goals* — mục tiêu chung là gì; (2) *Roles* — ai chịu trách nhiệm việc gì; (3) *Processes* — quy trình Git, review, họp hành ra sao; (4) *Interpersonal* — cách giao tiếp, hỗ trợ nhau khi kẹt việc.
- **RACI:** Ma trận phân quyền trách nhiệm (sẽ giải thích kỹ ở Slide 7).
- **Sprint (Iteration):** Khung thời gian làm việc ngắn cố định (ở đây mỗi Sprint dài 1 tuần hoặc nửa tuần), cuối mỗi Sprint bắt buộc có sản phẩm chạy được kiểm chứng.
- **GitHub Projects (S1.x – S3.x):** Bảng quản lý thẻ công việc (Kanban / Iteration board) gắn trực tiếp với repo GitHub để ai cũng nhìn thấy việc nào đang *Todo / In Progress / Done*.
- **Quota GPU:** Số giờ miễn phí dùng card đồ họa (GPU) mỗi tuần/ngày của các nền tảng đám mây như Kaggle (thường ~30 giờ/tuần với 2×T4) hoặc Google Colab.

---

## SLIDE 3 — Tổng Quan Đề Tài LM10 & Mục Tiêu Đồ Án

- **Thời lượng:** ~2.5 phút (20:02 – 20:04:30)
- **Mục tiêu:** Đảm bảo **cả 4 thành viên đều hiểu bản chất bài toán** Multi-hop QA, Prompt Compression, ý tưởng của IterCOMP, điểm mới của IterCOMP+, và yêu cầu chấm điểm của giảng viên.

### Lời thoại thuyết minh

> "Bây giờ mình vào phần quan trọng nhất để cả 4 bạn — dù làm dữ liệu, hạ tầng hay viết báo cáo — đều hiểu cùng một ngôn ngữ về đề tài **LM10**.
>
> **Trước hết, bài toán Multi-hop Question Answering là gì?**
> Khác với hỏi-đáp thông thường (*single-hop*) chỉ cần tìm đúng 1 câu trong 1 đoạn văn là có đáp án, **Multi-hop QA** là câu hỏi nhiều bước suy luận — thường 2 đến 4 bước — đòi hỏi phải **nối thông tin từ nhiều tài liệu khác nhau**.
> Mình lấy ngay một ví dụ có sẵn trong file test của repo để mọi người dễ hình dung: câu hỏi là *'Tác giả của tiểu thuyết Mùa Gió Bấc sinh ra ở tỉnh nào?'*. Đoạn văn 1 về cuốn *Mùa Gió Bấc* chỉ nói tác giả là *Trần Minh Khoa*, hoàn toàn không nói ông sinh ở đâu. Bạn phải đi sang đoạn văn 2 về *Trần Minh Khoa* mới thấy câu *'Ông sinh năm 1950 tại tỉnh Nghệ An'*. Như vậy phải nối 2 bước (2-hop) mới ra đáp án *Nghệ An*.
>
> **Vấn đề thực tế là gì?** Trong các bộ dữ liệu chuẩn, ngoài 2 đến 4 đoạn chứa bằng chứng thật, hệ thống đưa vào tổng cộng **10 đến 20 đoạn văn**, trong đó phần lớn là **đoạn gây nhiễu (distractor)** nói về các thực thể na ná nhau. Nếu tống toàn bộ 20 đoạn đó vào LLM: thứ nhất là **rất tốn token và chậm**; thứ hai là LLM rất dễ bị nhiễu, bị hiện tượng **'mất thông tin ở giữa' (lost in the middle)** nên trả lời sai.
>
> **Vậy Prompt Compression giải quyết thế nào?** Đó là nén ngữ cảnh đầu vào — lọc bỏ phần thừa để giữ lại phần tinh gọn nhất trước khi đưa cho LLM trả lời.
> Bài báo gốc **IterCOMP (ACL 2026)** giải quyết bài toán này theo hướng **lặp (iterative)** và **không cần huấn luyện lại mô hình (training-free)** — nghĩa là dùng trực tiếp các mô hình có sẵn mà không cần train thêm trọng số. Cơ chế gồm 2 bước lặp đi lặp lại tối đa 5 vòng:
> - **Bước 1 — Chấm điểm kép bằng `bge-m3`:** Tách mọi tài liệu thành từng câu riêng lẻ, chấm mỗi câu bằng tổ hợp tuyến tính $S = \lambda S_{\text{sem}} + (1 - \lambda) S_{\text{lex}}$, rồi giữ lại những câu có điểm vượt ngưỡng phân vị $k$ (ví dụ top 10% câu cao điểm nhất).
> - **Bước 2 — Phán đoán khả năng trả lời (Answerability Judgment):** Đưa tập câu đã gom được cho một LLM đóng vai 'giám khảo' hỏi xem: *'Chừng này bằng chứng đã đủ trả lời câu hỏi chưa?'*. Nếu đủ thì dừng luôn. Nếu chưa — chẳng hạn mới biết tác giả là *Trần Minh Khoa* nhưng chưa biết quê quán — LLM sẽ tự sinh **1 câu hỏi phụ (follow-up question)** là *'Trần Minh Khoa sinh ra ở đâu?'*. Câu hỏi phụ này trở thành truy vấn cho vòng 2 để kéo đúng câu ở bước suy luận tiếp theo lên.
>
> Điểm quan trọng về **phạm vi bài toán**: nhóm mình nén trực tiếp trên tập 10–20 đoạn có sẵn của dataset chứ **không gắn thêm bộ tìm kiếm (retriever) bên ngoài**, giống đúng thiết lập Table 8 trong bài báo gốc.
>
> Nhìn sang cột bên phải là **4 trụ cột đầu ra của nhóm mình**:
> 1. **Tái cài đặt và so sánh công bằng:** Chạy IterCOMP so với **5 baseline** (từ không nén, nén hoàn hảo lý thuyết, nén 1 vòng, đến 2 thư viện nổi tiếng của Microsoft là LLMLingua-2 và LongLLMLingua) trên 3 bộ tiếng Anh chuẩn là **MuSiQue, 2Wiki và HotpotQA**.
> 2. **Đề xuất cải tiến của nhóm — đặt tên là IterCOMP+:** Nhóm bổ sung 2 cải tiến nhẹ nhưng có cơ sở thực nghiệm rõ ràng:
>    - Thứ nhất (`expand_neighbors = 1`): khi chọn một câu, tự động giữ thêm **1 câu liền trước và 1 câu liền sau** trong cùng tài liệu — vì nhiều câu chứa đại từ kiểu *'Ông sinh tại...'* hoặc ngữ cảnh bổ sung nằm sát ngay câu được chọn.
>    - Thứ hai (`query_mode = concat`): ở vòng sau, thay vì chỉ tìm theo câu hỏi phụ đứng một mình, ta **nối câu hỏi gốc + câu hỏi phụ** để giữ neo ngữ cảnh ban đầu, tránh bị trôi đề tài.
> 3. **Mở rộng sang tiếng Việt trên ViMQA (300 mẫu):** Trong file yêu cầu môn học `LM-code_requirements.pdf`, giảng viên ghi rất rõ **khuyến khích và có điểm cộng** nếu làm dữ liệu tiếng Việt.
> 4. **Phân tích sâu:** Không chỉ ném ra bảng điểm rồi thôi mà phải có cả **ablation study** (cắt bỏ từng thành phần để đo đóng góp), phân tích theo số bước suy luận (**2-hop / 3-hop / 4-hop**), và **phân tích lỗi thủ công** theo 7 nhóm lỗi **E1–E7**.
>
> Cuối cùng là khung màu xanh đậm bên dưới — **3 sản phẩm bắt buộc của môn học**: một bài **Seminar tối đa 20 slide** (lúc seminar chưa bắt buộc phải có hết số liệu cuối), một **báo cáo định dạng ACL Short Paper viết bằng tiếng Anh tối đa 4 trang phần chính** (nộp PDF, tuyệt đối không tự ý bóp font hay chỉnh lề), và **mã nguồn + dữ liệu + notebook demo chạy được trên Colab** nén tải lên Google Drive."

### Giải thích khái niệm sâu hơn (phòng khi thành viên hỏi)

- **Điểm ngữ nghĩa ($S_{\text{sem}}$ — Semantic / Dense score):** Biến câu hỏi và câu văn thành vector số dày đặc (dense embedding) rồi lấy tích vô hướng. Ưu điểm: hiểu được đồng nghĩa, diễn đạt khác nhau (*"director"* khớp *"directed by"*, *"born in"* khớp *"native of"*).
- **Điểm từ vựng ($S_{\text{lex}}$ — Lexical / Sparse score):** Chấm độ trùng khớp từ khóa có trọng số quan trọng (tương tự BM25/SPLADE, do chính mô hình `bge-m3` xuất ra ở chế độ `return_sparse=True`). Ưu điểm: bắt cực chuẩn **tên riêng, năm sinh, mã sản phẩm** (*"Anna Kovac"*, *"Orbit X1"*) mà vector ngữ nghĩa đôi khi làm mờ.
- **Tại sao dùng `BAAI/bge-m3`?** Đây là mô hình embedding đa ngữ cực mạnh (hỗ trợ tốt cả tiếng Anh lẫn tiếng Việt), đặc biệt là **chỉ 1 lần mã hóa** đã trả ra đồng thời cả vector dense ($S_{\text{sem}}$) và trọng số lexical ($S_{\text{lex}}$), đúng như bài báo gốc dùng.
- **Phân vị $k$ (Percentile, ví dụ $k=90$):** Nếu một mẫu có 60 câu, phân vị thứ 90 là ngưỡng điểm cao hơn 90% số câu. Lọc các câu có điểm $> P_{90}$ tức là mỗi vòng chỉ nhặt khoảng **top 10% câu liên quan nhất** (~6 câu), giúp nén rất sâu.
- **Tại sao nén lặp (iterative) lại thắng nén 1 lần (single-pass)?** Ở ví dụ *Mùa Gió Bấc*, câu hỏi ban đầu **không hề chứa chữ "Trần Minh Khoa"**. Nếu chỉ chấm điểm 1 lần theo câu hỏi gốc, câu *"Ông sinh năm 1950 tại tỉnh Nghệ An"* sẽ bị điểm cực thấp và bị cắt mất! Chỉ nhờ vòng 1 tìm ra tên *Trần Minh Khoa* rồi sinh câu hỏi phụ thì vòng 2 mới lôi đúng câu *"Nghệ An"* lên được.
- **Baseline:** Các phương pháp đối chứng chuẩn mực để so sánh, chứng minh phương pháp chính có thực sự tốt hơn hay không.
- **Ablation Study (Nghiên cứu cắt bỏ):** Thí nghiệm tắt lần lượt từng bộ phận của hệ thống (ví dụ tắt điểm từ vựng, tắt điểm ngữ nghĩa, tắt phán đoán dừng sớm, tắt lặp) để chứng minh từng thành phần thực sự đóng góp bao nhiêu điểm.

---

## SLIDE 4 — Kiến Trúc Hệ Thống & Trạng Thái Kho Mã Nguồn

- **Thời lượng:** ~2 phút (20:04:30 – 20:06:30)
- **Mục tiêu:** Giúp cả nhóm thấy rõ 4 khối code nối với nhau ra sao, ai sở hữu khối nào, và yên tâm vì hệ thống đã có sẵn các cơ chế chống lỗi khi chạy trên Kaggle/Colab.

### Lời thoại thuyết minh

> "Chuyển sang Slide 4 để mọi người nhìn kiến trúc thực tế của kho mã nguồn `DACK-NLP`. Toàn bộ hệ thống chạy thành một đường ống 4 bước rất sạch, mỗi khối gắn thẳng với một màu đại diện của thành viên:
>
> - **Khối 1 (màu xanh ngọc — TV2):** `loaders.py` và `schema.py` chuẩn hóa cả 4 bộ dữ liệu vốn có định dạng gốc rất khác nhau về **duy nhất một định dạng JSONL thống nhất**. Nhờ vậy từ khối 2 trở đi, code chạy cho HotpotQA, MuSiQue hay tiếng Việt ViMQA là hoàn toàn giống hệt nhau.
> - **Khối 2 (màu xanh dương — TV1 & TV3):** Thư mục `compressors/` chứa mọi bộ nén đều kế thừa chung một giao diện `Compressor`. Nửa trên là **IterCOMP và IterCOMP+** do TV1 giữ (chạy vòng lặp `bge-m3` kết hợp LLM Judge tối đa 5 vòng); nửa dưới là **5 baseline** do TV3 phụ trách. Đầu ra của khối 2 luôn là một đoạn **ngữ cảnh đã nén** (`CompressionResult`).
> - **Khối 3 (màu cam — TV3):** `reader.py` và `llm.py` là **Reader dùng chung**. Mọi phương pháp sau khi nén xong đều ném ngữ cảnh nén qua **đúng một mô hình Reader và đúng một câu prompt đọc** để sinh câu trả lời ngắn. Điều này đảm bảo công bằng tuyệt đối khi so sánh.
> - **Khối 4 (màu tím — TV4):** `metrics.py`, `evaluate.py` và `error_analysis.py` lấy toàn bộ file `predictions.jsonl` để tự động tính hết các độ đo, xuất bảng Markdown/CSV, và trích xuất mẫu sai ra file Excel/CSV để gán nhãn lỗi E1–E7.
>
> Ở phía dưới, thanh điều phối `Runner` trong `pipeline.py` kết nối cả 4 khối dựa trên một file cấu hình duy nhất là `configs/default.yaml`. Mọi người chỉ cần gọi một dòng lệnh `scripts/run_pipeline.py` là nó tự chạy từ đầu tới cuối và ghi kết quả vào `outputs/<dataset>/<tag>/` gồm 3 file: `predictions.jsonl` (từng mẫu), `summary.json` (điểm trung bình), và `config.json` (lưu lại cấu hình đã chạy để sau này tái lập được 100%).
>
> Hai điểm cực kỳ đáng mừng ở 2 hộp dưới cùng:
> - Thứ nhất, **29/29 unit test và smoke test đã PASS sẵn** trong khoảng 2 giây trên CPU bằng `MockLLM` (LLM giả) và `TfidfScorer` (bộ chấm điểm giả chạy CPU) — cả luồng tiếng Anh lẫn tiếng Việt đều đã thông suốt.
> - Thứ hai, hệ thống đã tích hợp sẵn **Cache SQLite** và **Auto-resume**. Nếu bạn đang chạy 500 mẫu trên Kaggle mà bị ngắt mạng hoặc hết phiên ở mẫu thứ 230, lần sau bạn chỉ cần chạy lại **đúng câu lệnh cũ**, code tự đọc danh sách `id` đã xong và chạy tiếp từ mẫu 231, còn các lời gọi LLM trùng prompt đã nằm trong SQLite sẽ trả về ngay lập tức không tốn GPU hay tiền API lần hai."

### Giải thích khái niệm xuất hiện trên slide

- **Schema thống nhất (`schema.py`):** Bản thiết kế cấu trúc JSON cố định cho mọi mẫu dữ liệu gồm các trường chuẩn: `id`, `dataset`, `lang`, `question`, `answers`, `contexts` (mỗi đoạn có `title`, danh sách `sentences`, cờ `is_supporting`), `supporting_facts`, `hops`, `type`.
- **JSONL (JSON Lines):** File văn bản mà **mỗi dòng là một đối tượng JSON độc lập**. Ưu điểm vượt trội so với JSON thường: có thể ghi nối tiếp từng mẫu ngay khi chạy xong (`append_jsonl`), bị sập nguồn giữa chừng không bị hỏng cả file, rất hợp với cơ chế auto-resume.
- **SQLite Cache với SHA-256 (`llm.py`):** Trước khi gửi prompt tới LLM, code ghép `[tên_model, nội_dung_messages, temperature, max_tokens]` rồi băm bằng thuật toán **SHA-256** thành một mã định danh duy nhất. Nếu mã này đã có trong file `outputs/.cache/llm_cache.sqlite` thì lấy luôn kết quả cũ (chỉ lưu cache khi `temperature == 0`, tức đầu ra tất định).
- **Auto-resume:** Cơ chế tự động phục hồi tiến trình bằng cách kiểm tra những `id` nào đã được ghi vào `predictions.jsonl` để bỏ qua.
- **Unit test & Smoke test (`tests/`):** *Unit test* kiểm tra từng hàm nhỏ (ví dụ hàm chuẩn hóa tiếng Việt NFC, hàm tính F1, hàm đọc loader); *Smoke test* chạy thử toàn bộ pipeline từ đầu đến cuối trên dữ liệu mini (`tiny.jsonl`, `tiny_vi.jsonl`) để chắc chắn không có lỗi sập chương trình.
- **`MockLLM` và `TfidfScorer`:** Phiên bản mô phỏng siêu nhẹ chạy thuần CPU. *Tuyệt đối lưu ý:* chúng chỉ dùng để kiểm tra luồng code chạy đúng hay sai, **không dùng số điểm của chúng để báo cáo thực nghiệm**.
- **Cờ `--set` và `--tag`:** Cho phép ghi đè bất kỳ tham số nào trong `configs/default.yaml` ngay trên dòng lệnh (vd `--set methods.itercomp.lam=1.0 --tag itercomp_sem_only`) mà không cần sửa file cấu hình chung, tránh xung đột Git giữa 4 người.

---

## SLIDE 5 — Bộ Dữ Liệu & Thiết Lập Thực Nghiệm Chung

- **Thời lượng:** ~2 phút (20:06:30 – 20:08:30)
- **Mục tiêu:** Thống nhất quy mô mẫu (500 EN / 300 VI, seed 42), thông báo tin vui về ViMQA trên Hugging Face, và đưa ra con số mục tiêu từ bài báo gốc để cả nhóm biết kỳ vọng kết quả.

### Lời thoại thuyết minh

> "Sang Slide 5, mình thống nhất về **4 bộ dữ liệu** và **thiết lập thực nghiệm mặc định** mà cả nhóm sẽ dùng chung.
>
> Nhìn bảng trên cùng, chúng ta có **3 bộ tiếng Anh** giống bài báo gốc và **1 bộ tiếng Việt** mở rộng:
> 1. **HotpotQA (bản distractor):** Tập dev gốc có 7.405 mẫu, mỗi câu hỏi kèm 10 đoạn văn, chủ yếu là câu hỏi 2-hop và có sẵn nhãn câu bằng chứng vàng (`supporting_facts`) đến tận mức câu.
> 2. **2WikiMultiHopQA:** Dev gốc 12.576 mẫu, 10 đoạn/câu hỏi, có cả câu hỏi 2-hop và 4-hop (dạng so sánh bắc cầu). Theo bài báo gốc, riêng bộ này dùng ngưỡng phân vị $k = 85$ (giữ lại ~15% câu mỗi vòng, nhiều hơn mức $k = 90$ của hai bộ kia).
> 3. **MuSiQue (bản answerable — chỉ lấy câu trả lời được):** Dev gốc 2.417 mẫu, **khó nhất và dài nhất** vì có tới **20 đoạn văn/câu hỏi** và suy luận từ **2 đến 4 hop**, hơn nữa dữ liệu gốc chỉ đánh dấu bằng chứng ở mức đoạn (`is_supporting`) chứ không có mức câu. Vì độ khó cao và phân hóa rõ, mình chọn **MuSiQue làm bộ chính để chạy Ablation Study**.
> 4. **ViMQA (tiếng Việt):** Dev (`validation`) có 1.003 mẫu, 10 đoạn/câu hỏi, định dạng giống HotpotQA. Tin cực tốt cho bạn **TV2** là trang GitHub cũ bắt ký đơn User Agreement giờ không còn dùng nữa — **ViMQA đã được mở công khai hoàn toàn trên Hugging Face tại `nguyenlab/vimqa`** với giấy phép phi thương mại CC BY-NC-SA 4.0 (dùng cho đồ án học thuật thoải mái, chỉ cần trích dẫn Le et al., LREC 2022). TV2 chỉ cần chạy lệnh `prepare_data.py --hf nguyenlab/vimqa` là tải thẳng được luôn!
>
> Về **số lượng mẫu**: vì giới hạn GPU của nhóm sinh viên, mình không chạy hết toàn bộ hàng chục nghìn mẫu dev như bài báo mà thống nhất **lấy ngẫu nhiên cố định 500 mẫu cho mỗi bộ tiếng Anh và 300 mẫu cho ViMQA với cùng `seed = 42`** (Quyết định D1). Bạn TV2 sau khi chuẩn hóa sẽ commit file JSONL và danh sách ID vào `data/processed/` để cả 4 người chạy trên **cùng một tập mẫu y hệt nhau**, còn file gốc nặng trong `data/raw/` thì tuyệt đối không commit lên Git. Phòng trường hợp xấu nhất ViMQA gặp trục trặc, ta cũng đã có sẵn **Phương án B** là bộ y tế tiếng Việt `ViHERMES` hoặc dịch máy 300 mẫu HotpotQA.
>
> Nhìn sang hộp bên phải là **cấu hình mặc định và số đối chiếu của bài báo gốc**:
> - Model mặc định cho Reader và Judge là **`Llama-3.1-8B-Instruct`** cho tiếng Anh và **`Qwen2.5-7B-Instruct`** cho tiếng Việt, đều đặt **`temperature = 0.0`** để kết quả ổn định, lặp lại được.
> - Bộ chấm điểm là **`BAAI/bge-m3`** với $\lambda = 0.6$, tối đa 5 vòng lặp.
> - Đặc biệt mọi người để ý **con số tham chiếu (F1 / Ratio)** từ bài báo gốc: trên MuSiQue, không nén (Raw) chỉ được F1 **19.92**, còn IterCOMP nén xuống chỉ còn **14% độ dài gốc (Ratio 0.14)** mà F1 tăng vọt lên **27.36**! Trên 2Wiki từ 36.75 lên **39.69** (Ratio 0.37), HotpotQA từ 43.63 lên **51.78** (Ratio 0.19). Nghĩa là **vừa nén giảm 63–86% độ dài prompt, vừa giúp LLM trả lời chính xác hơn** nhờ loại bỏ nhiễu! Khi chạy xong trên tập 500 mẫu của nhóm, mình sẽ dùng các mốc này để kiểm tra xem cài đặt có đi đúng hướng không."

### Giải thích khái niệm xuất hiện trên slide

- **Tập `dev` / `validation`:** Trong các benchmark QA như HotpotQA/MuSiQue, tập `test` chính thức thường **ẩn đáp án** (dùng để nộp lên bảng xếp hạng), nên các nghiên cứu đều đánh giá trên tập `dev` (hoặc `validation`).
- **Distractor setting (cài đặt có đoạn nhiễu):** Bộ dữ liệu cung cấp sẵn 2–4 đoạn chứa đáp án trộn lẫn với 6–18 đoạn gây nhiễu có nội dung dễ nhầm lẫn.
- **Seed 42 (`sample_subset`):** Con số khởi tạo bộ sinh số ngẫu nhiên. Giữ cố định `seed = 42` đảm bảo bất kỳ ai chạy lại script cũng lấy ra đúng 500 câu hỏi giống hệt nhau.
- **`temperature = 0.0` (Greedy decoding):** Khi sinh chữ, LLM luôn chọn từ có xác suất cao nhất, loại bỏ tính ngẫu nhiên — bắt buộc trong thí nghiệm khoa học để kết quả tái lập được và dùng được SQLite cache.
- **CC BY-NC-SA 4.0:** Giấy phép Creative Commons yêu cầu ghi công tác giả (BY), không dùng cho mục đích thương mại (NC), và chia sẻ tương tự (SA) — hoàn toàn hợp lệ cho đồ án môn học.
- **Lưu ý riêng với ViMQA:** Các câu hỏi dạng *"... phải không?"* có đáp án chuẩn là **`đúng`** hoặc **`không`** (không phải "có/không" hay "yes/no"). Prompt `prompts/reader_vi.txt` và hàm chấm điểm `metrics.py` của repo đã được cấu hình sẵn cho quy tắc này.

---

## SLIDE 6 — Phân Vai 4 Thành Viên (Chốt Tên Thật Trong Buổi Họp)

- **Thời lượng:** ~3.5 phút (20:08:30 – 20:12) — *1.5 phút trình bày + 2 phút thảo luận & chốt tên thật*
- **Mục tiêu:** Làm rõ từng vai trò, khối lượng công việc cân bằng giữa 4 người, và **chốt ngay tên thật ứng với TV1, TV2, TV3, TV4**.

### Lời thoại thuyết minh

> "Slide 6 là nội dung rất quan trọng của buổi họp hôm nay: **phân vai cho 4 thành viên**. Mình đã chia sẵn khối lượng công việc thành 4 mảng khá độc lập về file code để mọi người ít bị đụng code (merge conflict) khi làm song song, và có cơ chế **review chéo theo cặp**:
>
> - **TV1 (màu xanh dương) — Tech Lead, Core Method & Tích hợp:**
>   Phụ trách cấu hình chung (`configs/default.yaml`), lõi thuật toán nén **IterCOMP & IterCOMP+**, bộ chấm điểm `scorer.py`, pipeline tích hợp `pipeline.py`, và prompt cho Judge. Ngoài ra TV1 giữ vai quản trị GitHub, ghi `decisions.md`, biên tập tổng thể báo cáo, và trực tiếp chạy thí nghiệm **IterCOMP + IterCOMP+** trên 3 bộ tiếng Anh. Review chéo với TV3.
> - **TV2 (màu xanh ngọc) — Dữ liệu, Mở rộng Tiếng Việt & Overleaf:**
>   Phụ trách toàn bộ mảng dữ liệu (`schema.py`, `loaders.py`, `prepare_data.py`, `data_stats.py`), tải và chuẩn hóa 4 bộ dữ liệu với seed 42, xuất bảng thống kê `data_stats.md`. TV2 cũng là người **làm chủ mảng tiếng Việt** (tinh chỉnh prompt `_vi.txt`, chạy & phân tích **ViMQA**) và **chủ dự án Overleaf** dựng template ACL Short Paper + file tài liệu tham khảo `references.bib`. Review chéo với TV4.
> - **TV3 (màu cam) — Hạ tầng LLM, Baselines & Demo:**
>   Phụ trách phần giao tiếp LLM (`llm.py`, `reader.py`, `prompts/reader_*`, `smoke_llm.py`), dựng server chạy model (vLLM/Ollama/API), điều phối quota GPU cho nhóm, chạy **5 baseline** (`raw`, `oracle`, `single_pass`, `llmlingua2`, `longllmlingua`), và đóng gói **notebook `demo.ipynb`** chạy lại trên Colab kèm link Google Drive cuối kỳ. Review chéo với TV1.
> - **TV4 (màu tím) — Đánh giá, Ablation, Kiểm thử & Phân tích lỗi:**
>   Phụ trách toàn bộ độ đo (`metrics.py`), 29 test trong `tests/`, các script tổng hợp kết quả (`evaluate.py --by-hops`) và phân tích lỗi (`error_analysis.py`). TV4 trực tiếp chạy **Ablation Study trên MuSiQue** và chủ trì **phân tích lỗi thủ công E1–E7** trên 50 mẫu sai (có 20 mẫu chấm chéo với một bạn khác để đo độ đồng thuận). Review chéo với TV2.
>
> *(Dừng lại hỏi cả nhóm — 2 phút)*:
> Bây giờ mình dừng lại khoảng 2 phút để cả nhóm chốt luôn nhé: ai có thế mạnh về dữ liệu/tiếng Việt/LaTeX để nhận **TV2**, ai rành chạy GPU Kaggle/Colab/vLLM để nhận **TV3**, và ai thích làm phân tích số liệu/ablation/error analysis (khâu chiếm trọng số điểm rất lớn trong báo cáo) để nhận **TV4**? Mọi người xung phong hoặc thảo luận nhanh để mình điền tên thật vào biên bản luôn."

### Giải thích khái niệm xuất hiện trên slide

- **Review chéo (Cross-review / Peer review):** Trước khi gộp code vào nhánh `main`, một bạn khác bắt buộc phải đọc lại Pull Request để soi lỗi logic, sai cấu hình hoặc thiếu test. Ghép cặp **TV1 ↔ TV3** (cùng làm sâu về LLM/Compressor) và **TV2 ↔ TV4** (cùng làm sâu về Dữ liệu/Độ đo/Tiếng Việt/Báo cáo) để người review thực sự hiểu bối cảnh.

---

## SLIDE 7 — Bản Đồ Sở Hữu Kho Mã Nguồn & Ma Trận Trách Nhiệm

- **Thời lượng:** ~1.5 phút (20:12 – 20:13:30)
- **Mục tiêu:** Cho mọi người cái nhìn một trang về toàn bộ 8 hạng mục công việc theo ma trận RACI và nhấn mạnh nguyên tắc **không tự ý sửa file dùng chung**.

### Lời thoại thuyết minh

> "Slide 7 tóm gọn lại toàn bộ phân công ở Slide 6 thành **Ma trận trách nhiệm RACI** gắn trực tiếp với từng thư mục trong repo để sau buổi họp, cứ thắc mắc 'việc này hỏi ai, ai duyệt PR' thì mở đúng slide này ra tra.
>
> Mình giải thích nhanh các ký hiệu ở hộp bên dưới:
> - **R/A (Responsible / Accountable — màu xanh đậm):** Người trực tiếp làm và chịu trách nhiệm chốt hạng mục đó.
> - **R:** Người trực tiếp thực thi (ví dụ viết báo cáo thì TV2, TV3, TV4 cùng viết các mục của mình, còn TV1 giữ vai **A** là biên tập và duyệt bản cuối cùng).
> - **Rev (màu xanh ngọc viền):** Người bắt buộc phải review Pull Request chéo cho hạng mục đó.
> - **C (Consulted):** Người cần trao đổi/phối hợp cùng (ví dụ TV2 chạy ViMQA sẽ phối hợp `C` với TV3 về server LLM).
> - **I (Informed):** Chỉ cần nắm tiến độ chung, không cần tham gia sâu.
>
> Một cảnh báo đỏ cực kỳ quan trọng ở góc phải dưới: hai file **`src/lm10/utils.py`** và **`src/lm10/data/schema.py`** là nền móng dùng chung cho **tất cả** các module khác. Nếu ai cần sửa đổi gì trong hai file này — ví dụ đổi tên trường JSON hay sửa hàm tách câu — thì **phải nhắn lên nhóm Zalo báo cả 3 bạn còn lại trước**, tránh làm gãy code của người khác."

### Giải thích khái niệm xuất hiện trên slide

- **RACI Matrix:** Công cụ quản trị dự án kinh điển để tránh 2 căn bệnh khi làm việc nhóm: (1) *cha chung không ai khóc* (mọi hạng mục đều có đúng 1 người giữ vai `A` chịu trách nhiệm cuối cùng), và (2) *dẫm chân lên nhau* (rõ ai làm `R`, ai duyệt `Rev`).

---

## SLIDE 8 — Kế Hoạch Thực Nghiệm & Phân Công Chạy Thí Nghiệm

- **Thời lượng:** ~2 phút (20:13:30 – 20:15:30)
- **Mục tiêu:** Giải thích chi tiết **4 nhóm thí nghiệm**, lý do phải khớp `rate` cho LLMLingua, từng độ đo đánh giá, và 7 mã lỗi `E1–E7`.

### Lời thoại thuyết minh

> "Slide 8 chi tiết hóa **4 nhóm thí nghiệm** mà chúng ta sẽ chạy trong 2 tuần tới — đây chính là phần 'xương sống' cho mục 6 của báo cáo ACL:
>
> - **Nhóm 1 — Bảng chính tiếng Anh (3 bộ × 500 mẫu = 1.500 mẫu/phương pháp):**
>   TV1 chịu trách nhiệm chạy `itercomp` và `itercomp_plus`; TV3 chạy 5 baseline (`raw`, `oracle`, `single_pass`, `llmlingua2`, `longllmlingua`).
>   Có một kỹ thuật so sánh công bằng rất quan trọng: vì `LLMLingua-2` và `LongLLMLingua` yêu cầu truyền vào tham số `rate` (tỉ lệ token muốn giữ lại), TV3 sẽ dùng cờ `--no-reader --limit 50` (chỉ nén, chưa gọi Reader để đỡ tốn thời gian) nhằm chỉnh `rate` sao cho **Ratio trung bình khớp với Ratio của IterCOMP** trên từng bộ dữ liệu. Nhờ vậy bảng so sánh sẽ cực kỳ thuyết phục: *cùng mức nén như nhau nhưng F1 của ai cao hơn?*
>
> - **Nhóm 2 — Mở rộng tiếng Việt (ViMQA, 300 mẫu):**
>   TV2 chủ trì chạy với `Qwen2.5-7B-Instruct` và `bge-m3` (vốn hỗ trợ đa ngữ sẵn) cùng bộ prompt `_vi.txt`. Lưu ý là `LongLLMLingua` mặc định dùng Llama-2-7B tiếng Anh kém tiếng Việt nên ở bảng ViMQA ta ưu tiên so sánh `raw`, `oracle` (ViMQA còn có sẵn config `gold_only` để đối chiếu), `single_pass`, `llmlingua2` (dùng XLM-RoBERTa đa ngữ nên chạy tiếng Việt ngon lành), `itercomp` và `itercomp_plus`. Ngoài ra code đã chuẩn hóa **Unicode NFC** để tránh lỗi cùng chữ 'Nghệ An' nhưng mã dấu khác nhau khiến EM bị chấm 0.
>
> - **Nhóm 3 — Ablation Study trên MuSiQue (TV4 phụ trách):**
>   TV4 chạy 5 biến thể cắt bỏ trên bộ khó nhất là MuSiQue bằng cờ `--set` và `--tag`:
>   1. `lam=1.0` (*chỉ dùng điểm ngữ nghĩa*) và `lam=0.0` (*chỉ dùng điểm từ vựng*) → chứng minh kết hợp điểm kép tốt hơn đứng riêng lẻ.
>   2. `percentile=80` → kiểm tra độ nhạy của ngưỡng lọc $k$ (giữ top 20% thay vì 10% thì F1 tăng bao nhiêu, Ratio phình ra bao nhiêu).
>   3. `max_iter=2` → kiểm tra đánh đổi giữa chi phí gọi LLM (chỉ tối đa 2 vòng thay vì 5) và chất lượng câu trả lời.
>   4. `itercomp_no_judge` → tắt dừng sớm theo phán đoán, ép chạy đủ 5 vòng xem có bị nhồi thêm câu nhiễu làm giảm điểm không.
>   5. `single_pass` → chính là biến thể bỏ hoàn toàn vòng lặp tinh chỉnh.
>
> - **Nhóm 4 — Đánh giá định lượng & Phân tích lỗi định tính E1–E7 (TV4 chủ trì):**
>   Chạy một lệnh `scripts/evaluate.py --by-hops` sẽ tự động sinh bảng đầy đủ **EM, F1, Ratio, số token, Evidence Recall, Answer-in-Context, số lời gọi LLM, số vòng lặp, độ trễ**, và tách riêng F1 theo **2-hop / 3-hop / 4-hop**.
>   Về định tính, lệnh `scripts/error_analysis.py --n 50` tự bốc ngẫu nhiên 50 mẫu sai (`EM = 0`) xuất ra CSV kèm cột gợi ý tự động `auto_hint`. TV4 cùng một bạn nữa sẽ **chấm độc lập chung 20 mẫu đầu** để tính tỉ lệ đồng thuận, gán vào **7 nhóm lỗi từ E1 đến E7**."

### Giải thích cặn kẽ toàn bộ các độ đo & 7 mã lỗi (để giải thích rõ khi có câu hỏi)

#### A. Các độ đo định lượng (`src/lm10/metrics.py`)
1. **EM (Exact Match — Khớp tuyệt đối, thang 0–100):** Sau khi chuẩn hóa (chữ thường, bỏ dấu câu, bỏ mạo từ `a/an/the` cho tiếng Anh, giữ nguyên cho tiếng Việt), câu trả lời dự đoán có trùng khớp 100% với ít nhất một đáp án vàng (hoặc bí danh `answer_aliases`) hay không. Trùng = 1, lệch dù chỉ 1 từ = 0.
2. **F1 (Token-level F1, thang 0–100):** Đo độ trùng lặp mức từ giữa câu dự đoán và đáp án vàng (trung bình điều hòa của *Precision* và *Recall* theo túi từ). Ví dụ dự đoán *"Hart Institute"* cho đáp án *"Hart Institute of Technology"* thì EM = 0 nhưng F1 = 66.7%. Lưu ý **quy tắc HotpotQA/ViMQA**: với câu trả lời `yes/no/đúng/không`, phải khớp tuyệt đối, nếu lệch thì F1 = 0 ngay.
3. **Ratio (Compression Ratio — Tỉ lệ nén):** `số token ngữ cảnh nén / số token ngữ cảnh gốc`. Ví dụ `Ratio = 0.15` nghĩa là chỉ giữ 15% độ dài ban đầu (giảm 85% token). **Càng nhỏ nén càng mạnh.**
4. **EvRecall (Evidence Recall — Độ phủ bằng chứng vàng):** Tỉ lệ câu vàng (với HotpotQA/2Wiki/ViMQA) hoặc đoạn vàng (với MuSiQue) còn được giữ lại sau khi nén. Nếu nén xong mà `EvRecall = 0.5` nghĩa là mất một nửa mắt xích bằng chứng → Reader gần như chắc chắn đoán mò!
5. **AnsInCtx (Answer-in-Context):** Đáp án vàng có xuất hiện trong văn bản sau nén hay không (0 hoặc 1). Vì `LLMLingua-2` và `LongLLMLingua` cắt từng từ/token lẻ tẻ nên không xác định được "câu nào còn giữ", `EvRecall` trả về `None` → ta dùng `AnsInCtx` để đo khả năng bảo toàn thông tin công bằng cho cả nhóm LLMLingua.
6. **`llm_calls` / `iterations` / `sec_per_q`:** Đo chi phí thực tế. `raw` hay `single_pass` chỉ tốn đúng **1 lời gọi LLM** (cho Reader); còn `itercomp` tốn **số vòng Judge + 1 lời gọi Reader** (tối đa 6 lời gọi). Đây là yếu tố phải thảo luận khi phân tích đánh đổi *chất lượng vs chi phí/độ trễ*.

#### B. 7 nhóm lỗi thủ công (`TAXONOMY` trong `scripts/error_analysis.py`)
- **E1 — Thiếu bằng chứng:** Câu/đoạn vàng bị bộ nén lọc rớt mất (không nằm trong ngữ cảnh nén).
- **E2 — Dừng sớm sai (Premature Stopping):** Judge ảo tưởng là đã đủ thông tin và báo `"answerable"` khi thực tế bằng chứng vẫn còn thiếu mắt xích.
- **E3 — Câu hỏi phụ bị trôi hoặc lặp:** Judge sinh ra câu hỏi phụ lạc đề hoặc lặp y hệt câu hỏi vòng trước (`stop_reason = repeated_query`), khiến vòng lặp dừng mà không tìm thêm được tin mới.
- **E4 — Hết số vòng tối đa (`max_iter`):** Đã chạy đủ 5 vòng nhưng vẫn chưa gom đủ thông tin (hay gặp ở câu hỏi 4-hop khó).
- **E5 — Reader suy luận sai dù đủ bằng chứng:** Bộ nén làm tròn vai (`EvRecall = 1` hoặc `AnsInCtx = 1`), nhưng mô hình Reader đọc hiểu sai hoặc tổng hợp nhầm.
- **E6 — Lệch định dạng (Format Mismatch):** Ý trả lời đúng nhưng bị chấm EM = 0 (ví dụ đáp án là *"1994"* nhưng model trả lời *"in the year 1994"*, hoặc khác cách viết tên riêng).
- **E7 — Nhãn dữ liệu sai / câu hỏi mơ hồ:** Bản thân tập dữ liệu gốc có đáp án thiếu bí danh hoặc câu hỏi đa nghĩa.

- **Tại sao 2 người phải chấm chung 20 mẫu đầu?** Để tính **Inter-annotator Agreement (tỉ lệ đồng thuận giữa 2 người gán nhãn)** — tiêu chuẩn học thuật của hội nghị ACL chứng minh tiêu chí phân loại lỗi E1–E7 là rõ ràng, khách quan chứ không phải cảm tính của một người.

---

## SLIDE 9 — Hạ Tầng GPU, Chiến Lược LLM & Tiết Kiệm Quota (TV3 Trình Bày)

- **Thời lượng:** ~4 phút (20:15:30 – 20:19:30) — *TV3 trình bày & cả nhóm kiểm kê quota GPU trực tiếp*
- **Mục tiêu:** Giải thích 3 cách chạy LLM (không phải sửa code vì đều dùng chuẩn OpenAI API), thống kê tổng quota GPU của 4 bạn, và chốt sơ bộ phương án chạy.

### Lời thoại thuyết minh

> *(TV1 chuyển lời)*: "Slide 9 mình mời bạn **TV3** dẫn phần hạ tầng GPU và chiến lược chạy LLM nhé — cả nhóm chuẩn bị báo luôn số giờ GPU Kaggle/Colab mình đang có."
>
> *(Lời thuyết minh cho TV3 / hoặc TV1 nói hỗ trợ nếu chưa chốt TV3 trước họp)*:
> "Về hạ tầng chạy mô hình, điểm rất tiện trong `src/lm10/llm.py` là hệ thống kết nối qua chuẩn **OpenAI-compatible Chat Completions API**. Nghĩa là chúng ta có **3 phương án triển khai** mà **không phải sửa bất kỳ dòng code Python nào**, chỉ cần đổi `base_url` và `model` trong config:
>
> - **Phương án A — Tự host bằng vLLM trên Kaggle hoặc Colab (Khuyến nghị nhất):**
>   Giống bài báo gốc dùng Llama-3-8B, ta chạy `vllm serve` với **`Llama-3.1-8B-Instruct`** (cho EN) hoặc **`Qwen2.5-7B-Instruct`** (không bị khóa quyền *gated*, tiếng Việt rất tốt).
>   Lưu ý kỹ thuật rất quan trọng cho Kaggle **2×GPU T4**: vì card T4 dùng kiến trúc cũ không hỗ trợ `bf16` nên bắt buộc truyền **`--dtype half`** (fp16), thêm **`--tensor-parallel-size 2`** để chia mô hình đều sang 2 card, và đặt **`--gpu-memory-utilization 0.8`** để **chừa lại 20% VRAM cho bộ chấm điểm `bge-m3`** chạy song song không bị tràn bộ nhớ (OOM). Nếu vẫn thiếu VRAM, ta chuyển sang bản **lượng tử hóa 4-bit (AWQ/GPTQ)** của đúng model đó.
> - **Phương án B — Ollama trên máy cá nhân có GPU rời:**
>   Bạn nào có laptop/PC card RTX từ 8GB VRAM trở lên chỉ cần `ollama pull qwen2.5:7b-instruct` và trỏ `base_url` về `localhost:11434/v1` — cực tiện để debug nhanh hoặc chạy các bộ lẻ.
> - **Phương án C — Gọi API OpenAI-compatible (như Groq, Together, OpenRouter, DeepInfra...):**
>   Là phương án dự phòng nếu GPU miễn phí không đủ. Tuy nhiên nếu dùng API trả phí thì **bắt buộc báo TV1 trước để chốt ngân sách**, và nhớ chỉ nạp API key qua biến môi trường (`OPENAI_API_KEY`), **tuyệt đối không lưu key vào code hay commit file `.env` lên GitHub**.
>
> Bên dưới là **4 quy tắc tiết kiệm GPU bắt buộc** cả nhóm phải tuân thủ:
> 1. Bất kỳ thí nghiệm mới nào cũng chạy **`--limit 50`** trước để kiểm tra xem Judge có trả JSON đúng không, Ratio có ổn không rồi mới thả chạy 500 mẫu.
> 2. Hết mỗi phiên Kaggle/Colab (mỗi phiên Kaggle thường tối đa 9–12 tiếng), **bắt buộc lưu lại file `outputs/.cache/llm_cache.sqlite`** lên Google Drive hoặc Kaggle Dataset để phiên sau nạp lại, tránh lãng phí GPU gọi lại các prompt cũ.
> 3. Nếu phiên bị ngắt giữa chừng, cứ bình tĩnh tải lại folder `outputs/` và chạy **đúng lệnh cũ** — cơ chế auto-resume sẽ tự nối tiếp.
> 4. **Ngay bây giờ mình kiểm kê nhanh luôn:** Mỗi bạn có mấy tài khoản Kaggle (mỗi nick được 30 giờ GPU/tuần) hoặc Colab Pro/máy cá nhân GPU không? Và đã có bạn nào xin quyền tải `Llama-3.1-8B-Instruct` trên Hugging Face chưa?"

### Giải thích khái niệm xuất hiện trên slide

- **vLLM:** Công cụ triển khai LLM mã nguồn mở tốc độ rất cao (nhờ kỹ thuật PagedAttention), biến một máy/notebook Kaggle thành một server trả API y hệt OpenAI (`http://localhost:8000/v1`).
- **Gated Model (Mô hình yêu cầu cấp quyền):** Meta yêu cầu người dùng đăng nhập Hugging Face và bấm đồng ý điều khoản sử dụng (License) trước khi tải `meta-llama/Llama-3.1-8B-Instruct`, sau đó đăng nhập bằng `HF_TOKEN`. Ngược lại `Qwen/Qwen2.5-7B-Instruct` mở tự do, không cần xin duyệt.
- **`--dtype half` (FP16) vs BF16:** Định dạng dấu phẩy động 16-bit để giảm một nửa VRAM so với FP32. Card Nvidia T4 trên Kaggle/Colab miễn phí chỉ hỗ trợ phần cứng cho FP16 (`half`), không hỗ trợ `bfloat16` (`bf16`).
- **`--tensor-parallel-size 2`:** Chia các ma trận trọng số của 1 model 8B thành 2 nửa chạy song song trên 2 GPU T4 (mỗi card 16GB → tổng 32GB VRAM).
- **Lượng tử hóa AWQ / GPTQ (Quantization):** Nén trọng số mô hình từ 16-bit xuống 4-bit, giúp giảm VRAM xuống còn ~5–6GB và chạy nhanh hơn nhiều trong khi độ chính xác gần như giữ nguyên.
- **VRAM & OOM (Out of Memory):** Bộ nhớ trên card đồ họa. Nếu `vLLM` chiếm hết 100% VRAM thì khi nạp thêm `bge-m3` (~2.2GB VRAM ở FP16) chương trình sẽ sập báo `CUDA out of memory` — đó là lý do phải đặt `--gpu-memory-utilization 0.8`.
- **Ollama:** Phần mềm cài trên máy cá nhân giúp tải và chạy các LLM nguồn mở chỉ bằng 1 dòng lệnh, có sẵn cổng API tương thích OpenAI ở port `11434`.

---

## SLIDE 10 — Lộ Trình Triển Khai 3 Sprint (14/12 – 31/12/2026)

- **Thời lượng:** ~1.5 phút (20:19:30 – 20:21)
- **Mục tiêu:** Khắc sâu **3 Sprint** và đặc biệt là **2 đường gạch đứt mốc cứng**: **Chốt số liệu 20h T7 26/12** và **Nộp sớm T4 30/12**.

### Lời thoại thuyết minh

> "Slide 10 là bản đồ thời gian toàn bộ **18 ngày** từ hôm nay 14/12 đến hạn cuối 31/12, chia thành **3 Sprint** rất rõ ràng:
>
> - **Sprint 1 (14/12 – 20/12) — Dựng nền tảng & Chạy thử MuSiQue:**
>   Hai ngày đầu (14–15/12) ta hoàn tất dữ liệu, thông được LLM và kiểm tra độ đo. Nửa cuối tuần, TV1 và TV3 cùng chạy xong thí nghiệm nền trên **MuSiQue** để chắc chắn toàn bộ pipeline chạy thật mượt mà. Song song đó, để tránh dồn viết báo cáo sang tuần cuối, đến **20h Chủ Nhật 20/12**, nhóm hoàn thành bản nháp 3 phần chưa cần số liệu là **Data (TV2), Related Work (TV3) và Problem Description (TV4)**.
>
> - **Sprint 2 (21/12 – 27/12) — Chạy đủ bảng chính, Tiếng Việt & Phân tích:**
>   Đây là tuần cao điểm chạy GPU: TV1 & TV3 quét đủ 3 bộ tiếng Anh (bảng chính), TV2 chạy ViMQA, TV4 chạy Ablation trên MuSiQue và gán nhãn lỗi E1–E7. Trong các ngày 23–24/12 viết nháp luôn **Intro, Method và Models/Baselines**.
>   Mọi người nhìn **đường gạch đỏ đứt nét**: **20h Thứ Bảy 26/12 là mốc CHỐT SỐ LIỆU (Data Freeze)**. Sau mốc này ta dừng chạy thí nghiệm mới để chốt bảng số chính thức và chuyển toàn lực sang viết phân tích.
>
> - **Sprint 3 (28/12 – 31/12) — Hoàn thiện báo cáo, Demo & Nộp sớm:**
>   - **20h Thứ Hai 28/12:** Xong mục 6 Results & Analysis, Abstract và Conclusion.
>   - **12h Thứ Ba 29/12:** Cả nhóm đọc chéo rà lỗi tiếng Anh, kiểm tra đúng chuẩn **ACL $\le 4$ trang**, đồng thời TV3 hoàn tất `demo.ipynb` và nén gói Google Drive.
>   - **20h Thứ Ba 29/12:** Xuất bản PDF cuối cùng.
>   - **Thứ Tư 30/12 (đường gạch cam):** **Nộp bài sớm trước hạn 1 ngày** để dự phòng mọi rủi ro mạng hay lỗi file trước hạn chót **31/12**."

### Giải thích khái niệm xuất hiện trên slide

- **Data Freeze (Đóng băng số liệu):** Nguyên tắc vàng khi viết bài báo khoa học theo nhóm — phải chốt một thời điểm cố định ngừng chỉnh sửa thí nghiệm để bảng số, biểu đồ, phân tích định lượng và định tính khớp nhau 100%, không bị cảnh người viết mục 6 xong thì người kia lại báo 'để mình chạy lại bảng mới'.

---

## SLIDE 11 — Đầu Việc Ưu Tiên 48 Giờ Đầu (Sprint 1: 14 – 15/12)

- **Thời lượng:** ~2 phút (20:21 – 20:23)
- **Mục tiêu:** Giao việc cụ thể từng người trong **tối nay (14/12)** và **ngày mai (15/12)** với tiêu chí xong rõ ràng (*mốc sớm* và *hoàn thành*), đồng thời hướng dẫn 3 lệnh chạy thử trên máy cá nhân.

### Lời thoại thuyết minh

> "Để không bị chậm ngay từ vạch xuất phát, Slide 11 liệt kê đúng **6 đầu việc ưu tiên trong 48 giờ đầu** — mọi người chú ý những việc có **mốc kiểm tra sớm lúc 20h tối nay (T2 14/12)** để đảm bảo không ai bị kẹt môi trường:
>
> 1. **`S1.1` — TV1 (xong 20h tối nay 14/12):** Đẩy toàn bộ thư mục `DACK-NLP` này lên GitHub, dựng bảng **GitHub Projects** với 3 Iteration S1–S3, tạo thẻ cho các việc và mời TV2, TV3, TV4 vào repo.
> 2. **`S1.7` — TV2 (xong 20h tối nay 14/12):** Cài thư viện `datasets`, chạy `prepare_data.py --dataset vimqa --hf nguyenlab/vimqa --hf-split validation --n 300`, kiểm tra loader đọc ra đúng schema tiếng Việt.
> 3. **`S1.8` — TV2 (mốc 20h tối nay / xong 20h T3 15/12):** Tối nay tải HotpotQA chuyển xong schema và gửi **3 mẫu đầu** lên nhóm để mọi người xác nhận định dạng chuẩn; đến 20h ngày mai hoàn tất nốt 2Wiki và MuSiQue, chạy `data_stats.py` và mở PR đẩy `data/processed/` lên repo.
> 4. **`S1.13` — TV3 (mốc 20h tối nay / xong 20h T3 15/12):** Tối nay gọi thành công **1 câu hỏi bất kỳ** qua LLM server (vLLM/Ollama/API) để xác nhận đường kết nối thông; đến 20h ngày mai chạy pass trọn vẹn `scripts/smoke_llm.py` — đặc biệt là bước kiểm tra Judge trả về **JSON parse được** với câu hỏi ví dụ *Silver Harbor*.
> 5. **`S1.18` — TV4 (mốc 20h tối nay / xong 20h T3 15/12):** Tối nay clone repo, đọc lướt codebase và chạy xanh **29/29 test** (`pytest -q`); đến 20h ngày mai rà kỹ từng công thức trong `metrics.py` (EM, F1, Ratio, EvRecall, AnsInCtx, quy tắc `đúng/không` tiếng Việt) để đảm bảo không có lỗi ẩn.
> 6. **`S1.2` — TV1 (xong 20h T3 15/12):** Sau khi TV3 báo kết quả `smoke_llm.py`, TV1 gửi bản nháp `configs/default.yaml` chốt chính thức tên model, tokenizer đếm Ratio, $\lambda$, $k$ để cả nhóm thống nhất.
>
> Ngay sau khi tắt họp tối nay, cả 4 bạn chỉ cần chạy đúng **3 dòng lệnh trong khung màu xanh đen ở dưới** trên máy cá nhân (mất chưa tới 1 phút, không cần GPU): cài gói cơ bản, chạy `pytest -q` thấy `29 passed`, và chạy thử 1 vòng `run_pipeline.py` trên tập `tiny` với `llm.type=mock` và `scorer.type=tfidf` là hiểu ngay cách toàn bộ hệ thống vận hành."

### Giải thích khái niệm xuất hiện trên slide

- **Mốc kiểm tra sớm (Checkpoint / Milestone):** Với những việc có rủi ro kỹ thuật (tải dữ liệu lớn, dựng GPU server), ta không đợi tới hạn cuối mới báo mà đặt một **mốc nhỏ trong ngày đầu** (gửi 3 mẫu / gọi được 1 câu LLM / chạy xanh 29 test) để nếu kẹt thì cả nhóm phát hiện và cứu ngay sau vài tiếng thay vì mất cả 2 ngày.
- **`smoke_llm.py`:** Script kiểm tra nhanh kết nối LLM bằng 3 câu hỏi ngắn (cả Anh & Việt) và 1 câu test prompt Judge xem mô hình có tuân thủ trả đúng cấu trúc JSON `{"answer", "missing_information", "follow_up_question"}` hay không.

---

## SLIDE 12 — Phân Công Báo Cáo ACL Short Paper & Seminar

- **Thời lượng:** ~1.5 phút (20:23 – 20:24:30)
- **Mục tiêu:** Phân công rạch ròi từng section của bài báo 4 trang trên Overleaf theo đúng yêu cầu trong `LM-code_requirements.pdf` và `report/README.md`.

### Lời thoại thuyết minh

> "Chuyển sang Slide 12 — phần quyết định trực tiếp điểm số cuối kỳ là **Báo cáo ACL Short Paper** và **Seminar**.
>
> Trong file yêu cầu của thầy/cô, báo cáo viết hoàn toàn bằng **tiếng Anh** theo đúng template **ACL Short Paper** (bật chế độ `final`), giới hạn **tối đa 4 trang nội dung chính** (tức là tổng cộng **8 cột** vì template ACL chia 2 cột/trang), còn phần **References và Appendix không tính vào giới hạn 4 trang**. Giảng viên nhấn mạnh rất kỹ là **tuyệt đối không được tự ý đổi font, thu nhỏ cỡ chữ, kéo lề hay ép giãn dòng** để nhồi chữ.
>
> Nhìn bảng phân bổ độ dài 8 cột bên trái — đây là sự phân công bám sát đúng người làm phần nào thì viết phần đó để viết sâu và nhanh nhất:
> - **TV1 (Biên tập tổng thể):** Viết **Abstract**, **Mục 1 Introduction**, **Mục 4 Method** (1.25 cột), **Mục 7–8 Conclusion & Summarization of Proposed Method**, và phần prompt trong Appendix.
> - **TV2 (Chủ dự án Overleaf):** Dựng sẵn project Overleaf từ `acl-style-files`, quản lý file trích dẫn `references.bib`, vẽ **hình ví dụ minh họa** cho Mục 2, viết phần **Data** trong Mục 5, phần **kết quả tiếng Việt (ViMQA)** trong Mục 6, và ví dụ dữ liệu ở Appendix.
> - **TV3:** Viết **Mục 3 Related Work** (0.75 cột — rất hợp vì TV3 cài các baseline LLMLingua/Single-pass), phần **Models & Baselines** trong Mục 5, và **Mục 9 Data, Source Code & Notebook** (gắn link Google Drive).
> - **TV4:** Viết **Mục 2 Problem Description** (0.5 cột), phần **Metrics** trong Mục 5, và giữ trọng tâm lớn nhất là **Mục 6 Results & Analysis** (tổng cộng **2.5 cột** — chiếm hơn 30% toàn bài báo, đúng yêu cầu 'trọng tâm là thực nghiệm và phân tích'), kèm bảng chi tiết và ví dụ lỗi trong Appendix.
>
> Một lưu ý rất quan trọng về học thuật: bất kỳ hình vẽ, sơ đồ hay bảng số nào ta mượn hoặc chỉnh sửa từ bài báo khác (ví dụ bảng đối chiếu số liệu bài báo IterCOMP) đều phải **ghi rõ nguồn trích dẫn**.
> Còn về **Seminar** ở hộp nhỏ góc phải dưới: giới hạn **không quá 20 slide** tính cả bìa và tài liệu tham khảo, đi đủ 9 mục theo đề cương môn học (lúc trình bày seminar có thể chưa cần số liệu thực nghiệm cuối)."

### Giải thích khái niệm xuất hiện trên slide

- **ACL Short Paper (`acl-style-files`, chế độ `final`):** Bộ template LaTeX chính thức của hội nghị ACL. Chế độ `review` sẽ đánh số dòng ngoài lề và ẩn tên tác giả (anonymous); để nộp đồ án, mình bật chế độ `final` để hiện tên nhóm và bỏ số dòng.
- **Cột (Column):** Template ACL trình bày 2 cột mỗi trang → 4 trang = 8 cột. Chia ngân sách độ dài theo từng cột (0.5c, 0.75c, 1.25c, 2.5c...) ngay từ đầu giúp không ai viết quá dài khiến cuối cùng phải cắt bỏ công sức của nhau.
- **Appendix (Phụ lục):** Phần đặt sau References, không bị giới hạn trang. Dùng để chứa các nội dung hỗ trợ như toàn văn prompt, ví dụ mẫu dữ liệu, bảng số phụ hoặc ví dụ phân tích lỗi — **nhưng không được đẩy kết quả chính sang Appendix** để lách luật 4 trang.

---

## SLIDE 13 — Quy Ước Làm Việc & 9 Quyết Định Kỹ Thuật Đã Chốt (D1–D9)

- **Thời lượng:** ~1.5 phút (20:24:30 – 20:26)
- **Mục tiêu:** Thống nhất kỷ luật Git, nhật ký kết quả, bảo mật key, và giải thích nhanh 9 quyết định thiết kế D1–D9 đã được cài sẵn trong code để mọi người hiểu *tại sao code viết như vậy*.

### Lời thoại thuyết minh

> "Slide 13 chốt lại **luật chơi làm việc chung** và **9 quyết định kỹ thuật (D1–D9)** đang được ghi nhận trong `docs/decisions.md`.
>
> Bên trái là **4 quy ước vận hành bắt buộc**:
> 1. **Luồng Git sạch:** Không ai được push code trực tiếp vào nhánh `main`. Làm việc gì thì tạo nhánh `feat/<tên-việc>`, xong thì mở Pull Request và nhờ bạn cùng cặp (**TV1↔TV3, TV2↔TV4**) review rồi mới merge.
> 2. **Tính tái lập:** Mọi bảng điểm đều phải chạy trên chung file `data/processed/*_dev500.jsonl` (seed 42) và chung Reader.
> 3. **Ghi nhật ký đầy đủ:** Hai thói quen cực kỳ có lợi khi viết báo cáo: hễ có thay đổi nào khác bài báo gốc (vd đổi model, đổi ngưỡng) thì ghi 1 dòng vào **`docs/decisions.md`**; hễ chạy xong đủ 500 mẫu (hoặc 300 với ViMQA) thì cập nhật ngay 1 dòng vào **`outputs/RESULTS.md`**. Sau này viết Mục 4 và Mục 5 chỉ việc mở hai file này ra là có đủ lý do không cần nhớ lại.
> 4. **Vệ sinh repo:** Tuyệt đối không commit file `.env`, API key, thư mục `data/raw/` (rất nặng), hay file cache `*.sqlite` (file `.gitignore` đã chặn sẵn, nhưng mọi người vẫn kiểm tra `git status` trước khi commit nhé).
>
> Bên phải là tóm tắt nhanh **9 quyết định kỹ thuật D1–D9** — cũng chính là những điểm nhóm mình cụ thể hóa thêm so với bài báo gốc:
> - **D1–D3:** Lấy 500 mẫu/bộ EN (seed 42); Reader+Judge mặc định Llama-3.1-8B (EN) / Qwen2.5-7B (VI) — sẽ chốt chính thức ở việc S1.2; dùng sẵn 10–20 đoạn của dataset không dùng retriever.
> - **D4–D6 (xử lý chi tiết chấm điểm):** Bài báo không nói rõ cách gộp hai thang điểm $S_{\text{sem}}$ và $S_{\text{lex}}$ khác đơn vị nên nhóm chuẩn hóa **min-max trong từng mẫu** trước khi cộng (**D4**); chấm điểm kèm tiền tố **`"Tiêu đề: câu"`** để câu chứa đại từ kiểu *"She was born..."* vẫn khớp tên thực thể của đoạn (**D5**); và khi lọc theo phân vị $k$, nếu nhiều câu trùng điểm khiến tập $> P_k$ bị rỗng thì tự động chuyển sang lấy $\ge P_k$ để không bị vòng lặp trắng (**D6**).
> - **D7–D9 (dừng sớm & công bằng):** Dừng sớm thêm khi Judge sinh lặp câu hỏi phụ cũ hoặc trả JSON hỏng, đồng thời lưu mã lý do `stop_reason` để TV4 phân tích lỗi (**D7**); mọi phương pháp dùng chung 1 Reader, câu trả lời do Judge sinh ra chỉ lưu lại phân tích chứ không dùng nộp thay Reader (**D8**); và cuối cùng, Ratio luôn tính trên cùng định dạng văn bản `render_context`, ở bảng chốt cuối sẽ đếm bằng **tokenizer thật của Reader** trên Hugging Face thay vì đếm regex xấp xỉ (**D9**)."

### Giải thích khái niệm xuất hiện trên slide

- **Min-max Normalization (D4):** Đưa dãy điểm về cùng đoạn $[0, 1]$ theo công thức $\tilde{x}_i = \frac{x_i - \min(x)}{\max(x) - \min(x)}$. Rất cần thiết vì điểm cosine dense thường nằm trong khoảng $[0.3, 0.8]$, trong khi điểm lexical sparse có thể lên tới $5, 10$ — nếu cộng thẳng mà không chuẩn hóa thì $S_{\text{lex}}$ sẽ lấn át hoàn toàn $S_{\text{sem}}$ dù $\lambda = 0.6$!
- **Regex Tokenizer vs HF Tokenizer (D9):** Để chạy test không cần tải model, mặc định `configs/default.yaml` đặt `tokenizer: null` (đếm xấp xỉ bằng biểu thức chính quy tách từ + dấu câu). Khi xuất bảng kết quả cuối đưa vào báo cáo, ta đặt `tokenizer: Qwen/Qwen2.5-7B-Instruct` (hoặc tokenizer của Llama) để đếm chính xác số lượng subword token mà LLM thực sự tiêu thụ.

---

## SLIDE 14 — Chốt Quyết Định Ngay Trong Buổi Họp & Bắt Đầu Sprint 1

- **Thời lượng:** ~4 phút (20:26 – 20:30)
- **Mục tiêu:** Chốt dứt điểm 4 mục ghi vào phần `## Quyết định` của biên bản `docs/meetings/2026-12-14-kickoff.md`, giải đáp thắc mắc cuối cùng và kết thúc đúng giờ 20:30.

### Lời thoại thuyết minh

> "Chúng ta đến Slide cuối cùng — dành đúng 4 phút còn lại để **chốt 4 điểm ghi thẳng vào biên bản họp** tại `docs/meetings/2026-12-14-kickoff.md` và gỡ mọi vướng mắc trước khi bắt đầu Sprint 1:
>
> 1. **Xác nhận lại lần cuối danh sách tên thật ứng với TV1, TV2, TV3, TV4** mà lúc nãy nhóm vừa chọn.
> 2. **Chốt phương án hạ tầng GPU / LLM** dựa trên báo cáo của TV3: tổng quota Kaggle/Colab của 4 bạn là bao nhiêu giờ, mình thống nhất chạy `vLLM` với `Llama-3.1-8B-Instruct` hay ưu tiên `Qwen2.5-7B-Instruct` cho cả EN & VI nếu không có nick HF duyệt Llama, và có cần phương án API dự phòng hay không?
> 3. **Chốt kênh giao tiếp & nhịp họp:** Nhóm Zalo dùng trao đổi nhanh hàng ngày, mọi việc theo dõi trên GitHub Projects (S1–S3), và mình hẹn cứng 2 buổi họp chốt tiếp theo: **20h Chủ Nhật 20/12** (soát kết quả Sprint 1) và **20h Thứ Bảy 26/12** (chốt số liệu Data Freeze cuối Sprint 2).
> 4. **Xác nhận lại 5 mốc tối nay (20h T2 14/12):** TV1 xong `S1.1`, TV2 xong `S1.7` và mốc `S1.8`, TV3 xong mốc `S1.13`, TV4 xong mốc `S1.18`.
>
> Nhìn nhanh sang cột hỏi đáp bên phải: có bạn nào hiện tại chưa cài được Python / chưa chạy được `pytest -q` không? Có ai đã xin quyền `Llama-3.1-8B-Instruct` trên Hugging Face chưa? Và trong 2 tuần tới có bạn nào trùng lịch thi cuối kỳ hay bận môn khác cần điều chỉnh nhẹ tiến độ thì báo luôn từ bây giờ để nhóm sắp xếp gối đầu nhé!
>
> *(Sau khi ghi nhận hết câu trả lời)*: Ok, cảm ơn cả nhóm đã họp rất tập trung và đúng giờ! Mình sẽ đẩy repo + biên bản lên ngay bây giờ rồi gửi link vào nhóm Zalo. Chúc nhóm mình khởi động Sprint 1 thật mượt mà!"

---

## Phụ Lục A — Bảng Tra Cứu Nhanh Khái Niệm (Mini Glossary cho Người Thuyết Trình)

| Thuật ngữ | Giải thích ngắn gọn, dễ hiểu (1–2 câu) |
| :--- | :--- |
| **Multi-hop QA** | Hỏi-đáp cần ghép bằng chứng từ 2–4 tài liệu khác nhau mới suy ra được đáp án (vd: phim → đạo diễn → nơi sinh). |
| **Distractor** | Các đoạn văn gây nhiễu đi kèm câu hỏi (có từ khóa gần giống nhưng không chứa đáp án) làm loãng sự chú ý của LLM. |
| **Prompt Compression** | Kỹ thuật rút gọn văn bản đầu vào cho LLM nhằm giảm chi phí token/độ trễ mà vẫn giữ nguyên (hoặc tăng) độ chính xác. |
| **Training-free** | Phương pháp không cần huấn luyện/fine-tune thêm trọng số, chỉ dùng mô hình sẵn có ở bước suy luận. |
| **Dual Scoring (`bge-m3`)** | Chấm điểm câu bằng tổ hợp độ tương đồng ngữ nghĩa ($S_{\text{sem}}$, dense) và khớp từ khóa có trọng số ($S_{\text{lex}}$, sparse). |
| **Answerability Judge** | Bước dùng LLM kiểm tra tập bằng chứng đã đủ trả lời chưa; nếu chưa thì nêu thông tin thiếu và sinh 1 câu hỏi phụ. |
| **IterCOMP+** | Biến thể cải tiến của nhóm: (a) lấy thêm $\pm 1$ câu lân cận cùng đoạn; (b) nối câu hỏi gốc + câu hỏi phụ làm truy vấn vòng sau. |
| **Single-pass** | Lọc câu bằng điểm kép đúng 1 lần theo câu hỏi gốc, không lặp, không gọi Judge — dùng làm baseline kiêm ablation *w/o iterative*. |
| **Oracle / Raw** | `Raw` = giữ 100% ngữ cảnh (không nén); `Oracle` = chỉ giữ đúng các đoạn vàng (cận trên lý thuyết về ngữ cảnh sạch). |
| **LLMLingua-2 / LongLLMLingua** | Hai baseline nén mức **token** phổ biến của Microsoft (dựa trên XLM-RoBERTa phân loại token và perplexity có điều kiện). |
| **EM / F1** | `EM`: khớp hoàn toàn sau chuẩn hóa; `F1`: độ trùng lặp mức từ (Precision & Recall). Cả hai tính theo thang 0–100. |
| **Ratio** | Tỉ lệ `token sau nén / token gốc` — càng nhỏ nghĩa là nén càng sâu. |
| **EvRecall / AnsInCtx** | `EvRecall`: tỉ lệ bằng chứng vàng còn giữ lại (mức câu/đoạn); `AnsInCtx`: đáp án vàng có xuất hiện trong ngữ cảnh nén không. |
| **Ablation Study** | Tắt từng thành phần của phương pháp (vd bỏ $S_{\text{lex}}$, bỏ Judge, giảm số vòng) để đo đóng góp thực sự của mỗi bộ phận. |
| **Unicode NFC** | Chuẩn mã hóa dấu tiếng Việt dựng sẵn (1 ký tự cho chữ có dấu) để tránh lỗi cùng chữ nhưng khác mã khiến EM = 0. |
| **vLLM / Ollama** | Công cụ chạy LLM mã nguồn mở và mở ra cổng API chuẩn OpenAI (`vLLM` mạnh cho server/Kaggle, `Ollama` gọn cho máy cá nhân). |
| **Gated Model** | Mô hình trên Hugging Face (như Llama-3.1) yêu cầu người dùng bấm đồng ý điều khoản trước khi tải bằng `HF_TOKEN`. |
| **AWQ / GPTQ** | Kỹ thuật lượng tử hóa nén trọng số model xuống 4-bit để giảm mạnh VRAM mà ít mất chất lượng. |
| **Data Freeze** | Thời điểm chốt cứng toàn bộ số liệu thực nghiệm (20h T7 26/12) để tập trung viết và đồng bộ báo cáo. |

---

## Phụ Lục B — Bộ Câu Hỏi Thường Gặp Trong Buổi Họp (Q&A Cheat Sheet)

1. **Hỏi: Tại sao mình không chạy hết toàn bộ tập dev như bài báo gốc mà chỉ lấy 500 mẫu (và 300 mẫu ViMQA)?**
   > **Trả lời:** Tập dev gốc của 2Wiki lên tới 12.576 mẫu, HotpotQA 7.405 mẫu, MuSiQue 2.417 mẫu — tổng hơn 22.000 mẫu × 7 phương pháp sẽ vượt xa quota GPU miễn phí Kaggle/Colab trong 2 tuần. Bài toán yêu cầu môn học (`LM-code_requirements.pdf`) cho phép điều chỉnh quy mô thực nghiệm miễn là **giải thích rõ lý do và so sánh công bằng trên cùng tập mẫu** (đã ghi thành Quyết định D1, cố định `seed = 42`).

2. **Hỏi: Nếu không xin được quyền `Llama-3.1-8B-Instruct` trên Hugging Face hoặc thiếu VRAM trên Kaggle T4 thì sao?**
   > **Trả lời:** Ta chuyển sang dùng **`Qwen/Qwen2.5-7B-Instruct`** cho cả tiếng Anh và tiếng Việt (hoặc bản AWQ 4-bit). `Qwen2.5-7B-Instruct` không bị gated, tải trực tiếp không cần duyệt, nhẹ hơn một chút và hỗ trợ tiếng Việt tốt hơn hẳn Llama. Chỉ cần thống nhất đổi trong `configs/default.yaml` (việc `S1.2`) và cập nhật 1 dòng vào `docs/decisions.md`.

3. **Hỏi: Tại sao IterCOMP đã có LLM Judge sinh ra trường `"answer"` rồi, mình không lấy luôn đáp án đó mà phải gọi thêm 1 lần `Reader` nữa?**
   > **Trả lời:** Theo Quyết định D8, nếu dùng đáp án của Judge cho IterCOMP còn các baseline khác (Raw, Single-pass, LLMLingua) lại dùng Reader, thì hai bên khác nhau cả về prompt lẫn cách suy luận — không còn so sánh công bằng chất lượng **nén prompt** nữa. Do đó mọi phương pháp đều đẩy ngữ cảnh nén vào **chung 1 Reader + 1 prompt**; còn `judge_answer` vẫn được lưu lại trong `predictions.jsonl` để phân tích thêm nếu muốn.

4. **Hỏi: Mình không có máy GPU mạnh thì có làm được việc ở TV1, TV2 hay TV4 không?**
   > **Trả lời:** Hoàn toàn được! TV2 (chuẩn hóa dữ liệu, thống kê, Overleaf) và TV4 (unit test, tính metrics, tổng hợp bảng `evaluate.py`, gán nhãn lỗi `error_analysis.py`) chạy chủ yếu trên CPU. Khi cần chạy thí nghiệm thật (`itercomp`, `ablation`, `vimqa`), cả nhóm đều dùng chung quy trình chạy trên **Kaggle (2×T4 miễn phí) hoặc Colab** theo hướng dẫn trong `notebooks/README.md`, và chia sẻ file `llm_cache.sqlite` cho nhau.

5. **Hỏi: Làm sao kiểm tra chắc chắn `LongLLMLingua` hoặc `LLMLingua-2` không bị thiệt thòi hay lợi thế gian lận về độ dài nén?**
   > **Trả lời:** Vì hai phương pháp này cần truyền tham số `rate`, TV3 sẽ chạy nhanh `run_pipeline.py --method llmlingua2 --dataset musique --no-reader --limit 50` (chỉ nén, không gọi Reader) để đo `Ratio` trung bình, chỉnh `rate` sao cho `Ratio` khớp xấp xỉ với `Ratio` của IterCOMP trên từng dataset rồi mới chạy đủ 500 mẫu với Reader.

6. **Hỏi: Lúc trình bày Seminar trên lớp nhóm mình có phải có đủ hết bảng điểm thực nghiệm chưa?**
   > **Trả lời:** Theo mục II trang 6 của `LM-code_requirements.pdf`, **lúc seminar không bắt buộc phải có kết quả huấn luyện/thực nghiệm cuối cùng**; trọng tâm seminar (≤ 20 slide) là giúp người nghe hiểu rõ bài toán, các hướng tiếp cận, bộ dữ liệu, phương pháp dự kiến và kế hoạch thực nghiệm/phân tích. Tuy nhiên nếu kịp có số liệu nền trên MuSiQue từ cuối Sprint 1 thì bài seminar sẽ cực kỳ ấn tượng.

7. **Hỏi: Nếu ViMQA có vấn đề khi tải hoặc chất lượng dữ liệu có lỗi thì xử lý sao?**
   > **Trả lời:** TV2 sẽ kiểm tra ngay trong tối nay (`S1.7`). Nếu Hugging Face `nguyenlab/vimqa` gặp sự cố, ta chuyển ngay sang **Phương án B** đã chuẩn bị sẵn trong `data/README.md`: (1) dùng bộ multi-hop tiếng Việt công khai `ura-hcmut/ViHERMES` (chỉ cần viết thêm 1 hàm loader trong `loaders.py`), hoặc (2) dịch máy 300 mẫu HotpotQA giữ nguyên chỉ số câu `supporting_facts` và ghi rõ hạn chế trong báo cáo.

8. **Hỏi: Mình chưa quen quy trình Git nhánh `feat/` và Pull Request thì làm thế nào?**
   > **Trả lời:** Cực kỳ đơn giản, chỉ có 4 bước: `git checkout -b feat/ten-viec` → sửa code & chạy `pytest -q` → `git push -u origin feat/ten-viec` → lên GitHub bấm *Create Pull Request* và tag bạn review chéo (`TV1↔TV3`, `TV2↔TV4`). TV1 sẽ hỗ trợ cầm tay chỉ việc PR đầu tiên trong ngày mai để ai cũng quen tay.

---

## Phụ Lục C — Checklist 10 Phút Trước Khi Bắt Đầu Họp

- [ ] Mở sẵn file slide `docs/meetings/kickoff_slides/kickoff_meeting.pdf` ở chế độ toàn màn hình (16:9).
- [ ] Mở sẵn `docs/meetings/2026-12-14-kickoff.md` ở một cửa sổ riêng để điền trực tiếp phần `## Quyết định` và tên thật TV1–TV4 trong lúc họp.
- [ ] Mở sẵn terminal trong thư mục `DACK-NLP` (nếu muốn demo nhanh 3 giây lệnh `pytest -q` cho cả nhóm thấy 29 test xanh ngay tại chỗ).
- [ ] Chuẩn bị sẵn link kế hoạch chi tiết (GRPI/RACI) và tài khoản GitHub để tạo repo & mời 3 bạn ngay sau khi kết thúc họp.
