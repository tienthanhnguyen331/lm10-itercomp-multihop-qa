# Báo cáo ACL Short Paper — owner Overleaf: TV2, biên tập: TV1

Khung LaTeX có sẵn trong thư mục này: `main.tex` + mỗi section 1 file trong `sections/` (ai viết phần nào chỉ sửa
file của mình), `tables/` (bảng do `python scripts/make_tables.py` sinh rồi chép từ `outputs/tables/`),
`figs/` (hình do `python scripts/plot_tradeoff.py` sinh rồi chép từ `outputs/figs/`), `references.bib`,
`acl.sty` + `acl_natbib.bst` (từ github.com/acl-org/acl-style-files).

Đưa lên Overleaf: nén thư mục `report/` thành zip → Overleaf → New Project → Upload Project.
Cập nhật một section: mở file đó trên Overleaf → chép nội dung mới từ GitHub vào → Recompile.

1. Dự án Overleaf tạo từ khung này (template ACL chính thức, chế độ final, Short Paper).
2. Không đổi font, cỡ chữ, lề, khoảng cách. Nội dung chính ≤ 4 trang; References và Appendix không tính trang.
3. Viết bằng tiếng Anh. Nộp PDF.

| Section | Người viết | Độ dài |
| --- | --- | --- |
| Abstract, 1 Introduction | TV1 | ~150 từ + 0.75 cột |
| 2 Problem Description | TV4 (hình ví dụ: TV2) | 0.5 cột |
| 3 Related Work | TV3 | 0.75 cột |
| 4 Method | TV1 | 1.25 cột |
| 5 Experimental Setup | TV2 data · TV3 models/baselines · TV4 metrics | 1 cột |
| 6 Results and Analysis | TV4 (tiếng Việt: TV2) | 2.5 cột |
| 7 Conclusion and Future Work, 8 Summarization of the proposed method | TV1 | 0.75 cột |
| 9 Data, source code and notebook | TV3 | link Google Drive |
| References (`references.bib`) | TV2 | — |
| Appendix | TV1 prompt · TV2 ví dụ dữ liệu · TV4 kết quả chi tiết, ví dụ lỗi | — |

Mốc (bắt đầu T4 16/12, hạn nộp 31/12/2026, nộp sớm trước 12h T3 29/12): Data, Related Work, Problem Description nháp 20h CN 20/12 →
Intro, Method, Models/Baselines nháp 23–24/12, Results nháp bằng số tạm từ 24/12 → chốt số 20h T7 26/12 →
Results + kết quả tiếng Việt xong 20h CN 27/12 (review) → Abstract, Conclusion, đọc chéo đến 12h T2 28/12 →
bản cuối 20h T2 28/12 → nộp trước 12h T3 29/12 (30–31/12 là ngày đệm).
Hình/bảng lấy hoặc sửa từ bài khác phải ghi nguồn.
