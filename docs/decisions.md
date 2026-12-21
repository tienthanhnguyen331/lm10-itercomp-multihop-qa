# Nhật ký quyết định kỹ thuật — owner: TV1

Mọi điểm khác bài báo IterCOMP hoặc thay đổi cấu hình đều ghi ở đây (dùng lại cho mục Method / Experimental Setup của báo cáo).

| # | Ngày | Người | Quyết định | Lý do |
| --- | --- | --- | --- | --- |
| D1 | 06/12 | TV1 | Lấy 500 mẫu ngẫu nhiên / dataset (seed 42), mọi phương pháp dùng chung tập id | Giới hạn GPU; bài báo chạy toàn bộ dev |
| D2 | 06/12 | TV1 | Reader + judge: Llama-3.1-8B-Instruct (EN), Qwen2.5-7B-Instruct (VI) | Bài báo dùng LLaMA-3-8B; bản Instruct trả lời ngắn ổn định hơn. Đã chốt 17/12 (S1.2): smoke test trên Kaggle T4 x2 (float16, 2 GPU) đạt, judge trả JSON đọc được |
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
| D13 | 17/12 | TV1 | Số mẫu: 500 câu/bộ tiếng Anh (MuSiQue, 2Wiki, HotpotQA), 300 câu ViMQA, seed 42 (TV2 đã tạo, merge PR #1). Review 20/12: nếu IterCOMP ≤ 8 giây/câu (đo bằng `timing.jsonl`) thì mở rộng MuSiQue lên đủ 2.417 câu ở S2; nếu phải giảm thì lấy tập con của 500 câu đã có, không lấy mẫu lại | Vừa quota GPU (Kaggle ~30 giờ/tuần/người). Mẫu ngẫu nhiên cỡ khác không chứa tập 500, nên mọi bảng phải dùng chung tập id |
| D14 | 17/12 | TV1 | Mức nén baseline theo IterCOMP: lấy Ratio trung bình của IterCOMP trên 50 câu đầu của từng bộ (MuSiQue từ S1.4; 2Wiki, HotpotQA: TV1 chạy `--limit 50` trước 20h CN 20/12; ViMQA: TV2 lấy từ lần chạy IterCOMP đầu). LLMLingua-2, LongLLMLingua đặt `rate` = Ratio đó (làm tròn 0.05); Selective-Context `reduce_ratio` = 1 − Ratio; truyền bằng `--set` theo từng bộ. Bảng vẫn báo Ratio thực đo. ViMQA dùng k = 90 như HotpotQA | So sánh F1 ở cùng mức nén; bài gốc không có thực nghiệm tiếng Việt |
| D15 | 18/12 | TV1 | Prompt judge theo Table 7 bài báo (`answerability_en_paper.txt`, `answerability_vi_paper.txt`): judge chỉ phán đủ/chưa đủ (`answerable`/`unanswerable`), coi là đủ khi ghép nhiều câu suy ra được đáp án; không bắt judge đưa đáp án. Prompt cũ giữ lại để đối chiếu | A/B trên 50 câu MuSiQue: số vòng TB 2.84 → 2.24 (bài báo ≈ 2.3 nếu tính theo tỉ lệ 2/3/4-hop của tập 500), dừng vì trả lời được 2 → 18, Ratio 0.195 → 0.177; F1 43.9 → 42.1 (8 câu đổi: 3 tốt hơn, 5 kém hơn, trong mức dao động). Ưu tiên bám sát bài báo |
| D16 | 18/12 | TV1 | Mỗi cấu hình chạy 1 lần; không yêu cầu kết quả trùng khớp tuyệt đối giữa các phiên | vLLM gộp batch trên 2 GPU nên temperature 0 vẫn lệch nhẹ giữa các phiên (IterCOMP prompt cũ, cùng 50 câu: F1 44.6 lần 1, 43.9 lần 2). Cache giữ nguyên câu trả lời trong một phiên; so sánh giữa phương pháp dùng paired bootstrap trên cùng tập id; ghi hạn chế này trong báo cáo |
| D17 | 19/12 | TV3 | Mức nén (`rate`) trên MuSiQue chốt theo sweep thực đo: `llmlingua2` đặt `rate = 0.35` (Ratio thực đo `0.182` trên 50 mẫu); `longllmlingua` đặt `rate = 0.20` (Ratio thực đo `0.188` trên 20 mẫu, dùng `device_map=auto` trên Kaggle T4 x2) | Khớp sát Ratio của IterCOMP trên MuSiQue (`0.183`, 500 mẫu) theo tinh thần D14 (so sánh F1 ở cùng mức nén). `LLMLingua-2` lọc ở mức subword nội bộ nên `rate = 0.20` chỉ cho Ratio `0.088`; cần `rate = 0.35` mới đạt Ratio ~`0.18` |
| D18 | 20/12 | TV1 | Ablation `itercomp_no_judge` (`use_answerability: false`) dùng prompt riêng chỉ sinh câu hỏi phụ (`prompts/followup_only_{en,vi}.txt`, có danh sách `{previous_questions}`) và không gọi LLM ở vòng cuối `it == max_iter` | Với prompt D15 (`answerability_*_paper.txt`), judge để trống `follow_up_question` khi phán `answerable`, khiến `itercomp_no_judge` trước đó vẫn dừng sớm ở nhánh `no_follow_up` giống hệt `itercomp`. Tách prompt giúp ablation thật sự bỏ phán đoán dừng sớm mà vẫn tránh lãng phí 1 lời gọi LLM ở vòng cuối |

Mẫu dòng mới: `| D19 | dd/mm | TVx | ... | ... |`
