# Nhật ký quyết định kỹ thuật — owner: TV1

Mọi điểm khác bài báo IterCOMP hoặc thay đổi cấu hình đều ghi ở đây (dùng lại cho mục Method / Experimental Setup của báo cáo).

| # | Ngày | Người | Quyết định | Lý do |
| --- | --- | --- | --- | --- |
| D1 | 06/12 | TV1 | Lấy 500 mẫu ngẫu nhiên / dataset (seed 42), mọi phương pháp dùng chung tập id | Giới hạn GPU; bài báo chạy toàn bộ dev |
| D2 | 06/12 | TV1 | Reader + judge: Llama-3.1-8B-Instruct (EN), Qwen2.5-7B-Instruct (VI) | Bài báo dùng LLaMA-3-8B; bản Instruct trả lời ngắn ổn định hơn. Chốt lại ở việc 1.2 |
| D3 | 06/12 | TV1 | Dùng sẵn các đoạn của dataset (20 MuSiQue, 10 2Wiki/HotpotQA), không dùng retriever | Giống Table 8 bài báo |
| D4 | 06/12 | TV1 | Chuẩn hoá min-max S_sem và S_lex trong từng mẫu trước khi cộng với λ | Bài báo không nói hai điểm đưa về cùng thang thế nào |
| D5 | 06/12 | TV1 | Chấm điểm câu dạng "Tiêu đề: câu" (`score_with_title`) | Câu chứa đại từ vẫn khớp được thực thể của tài liệu |
| D6 | 06/12 | TV1 | Giữ câu có điểm > phân vị k; nếu không có câu nào thì lấy ≥ | Tránh vòng lặp rỗng khi nhiều điểm bằng nhau |
| D7 | 06/12 | TV1 | Dừng sớm thêm khi câu hỏi phụ lặp lại hoặc JSON hỏng | Tránh tốn lời gọi vô ích; vẫn ghi `stop_reason` để phân tích |
| D8 | 06/12 | TV1 | Mọi phương pháp dùng chung reader + prompt; câu trả lời của judge chỉ lưu để phân tích | So sánh công bằng giữa các phương pháp nén |
| D9 | 06/12 | TV1 | Ratio tính trên cùng định dạng ngữ cảnh (`render_context`); bảng cuối đếm bằng tokenizer của reader | Ratio so sánh được giữa các phương pháp |
| D10 | 16/12 | TV1 | Sinh văn bản: temperature 0; max tokens 64 (reader, cắt còn 32 khi đọc), 160 (judge) | Bài gốc không công bố; temperature 0 để tái lập được và dùng được cache |
| D11 | 16/12 | TV1 | Đếm token bằng regex khi chạy; bảng cuối đếm lại bằng tokenizer của reader (`recount_tokens.py`) | Số liệu đồng nhất giữa các máy Kaggle/Colab, không phụ thuộc quyền tải tokenizer |
| D12 | 16/12 | TV1 | Chạy song song `--workers` 8–16 mẫu tới vLLM | Chỉ đổi tốc độ, không đổi kết quả từng mẫu (temperature 0) |

Mẫu dòng mới: `| D13 | dd/mm | TVx | ... | ... |`
