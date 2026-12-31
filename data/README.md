# Dữ liệu — owner: TV2

`data/raw/` chứa file gốc (không commit, mỗi người tự tải); `data/processed/` chứa file đã chuẩn hoá (commit để cả nhóm dùng chung).

| Dataset | File gốc cần đặt vào `data/raw/` | Nguồn | Số mẫu dev | Đoạn / câu hỏi |
| --- | --- | --- | --- | --- |
| HotpotQA (distractor) | `hotpot_dev_distractor_v1.json` | trang chính thức hotpotqa.github.io | 7.405 | 10 |
| 2WikiMultiHopQA | `2wiki/dev.json` | GitHub `Alab-NII/2wikimultihop` (file data zip) | 12.576 | 10 |
| MuSiQue (answerable) | `musique_ans_v1.0_dev.jsonl` | GitHub `StonyBrookNLP/musique` (script tải dữ liệu) | 2.417 | 20 |
| ViMQA | tự tải bằng `--hf` (xem dưới) | Hugging Face `nguyenlab/vimqa`, công khai, không cần đăng ký, giấy phép CC BY-NC-SA 4.0 | 1.003 (split `validation`) | 10 |

Số mẫu dev và số đoạn theo bài báo IterCOMP (Table 8) và trang dataset ViMQA; kiểm tra lại khi tải.
Trang GitHub cũ `vimqa/vimqa` (nơi có mẫu User Agreement) hiện không còn truy cập được — không cần gửi đơn nữa.

## Chuẩn hoá + lấy mẫu

```bash
python scripts/prepare_data.py --dataset hotpotqa --input data/raw/hotpot_dev_distractor_v1.json --n 500
python scripts/prepare_data.py --dataset 2wiki    --input data/raw/2wiki/dev.json --n 500
python scripts/prepare_data.py --dataset musique  --input data/raw/musique_ans_v1.0_dev.jsonl --n 500
python scripts/prepare_data.py --dataset vimqa    --hf nguyenlab/vimqa --hf-split validation --n 300
# Cả 1.003 câu ViMQA (D27), kèm kiểm tra 300 câu cũ không đổi
python scripts/prepare_data.py --dataset vimqa    --hf nguyenlab/vimqa --n 0 --output data/processed/vimqa_dev_full.jsonl --check-against data/processed/vimqa_dev300.jsonl
python scripts/data_stats.py data/processed/*_dev500.jsonl data/processed/vimqa_dev_full.jsonl > docs/data_stats.md
```

Kết quả: `data/processed/<dataset>_dev<n>.jsonl` + `<...>.ids.txt`. Schema xem `src/lm10/data/schema.py`.

## Lưu ý ViMQA

- Không phải câu nào cũng nhiều bước: trong 300 câu đầu có 110 câu chỉ cần một đoạn văn. `hops` là số đoạn văn vàng của từng câu; trường `type` gốc luôn ghi `bridge` nên không dùng để phân loại.
- ViMQA gồm cả câu hỏi yes/no và câu hỏi cần đáp án thông tin tự do. Với câu hỏi dạng "... phải không?", prompt `reader_vi.txt` yêu cầu trả lời `đúng` / `không`; các câu hỏi khác cần trả lời ngắn gọn theo bằng chứng, không ép mọi đáp án thành hai từ này.
- Dataset có thêm config `gold_only` (chỉ giữ đoạn vàng) — dùng được thay cho phương pháp Oracle khi kiểm tra.
- Giấy phép phi thương mại (NC): dùng cho đồ án được, phải trích dẫn Le et al., LREC 2022.

## Phương án B nếu không tải được ViMQA

1. ViHERMES (multi-hop tiếng Việt về văn bản y tế, công khai trên GitHub `ura-hcmut/ViHERMES`) — viết thêm loader.
2. Dịch máy 300 mẫu HotpotQA sang tiếng Việt (giữ nguyên `supporting_facts` theo chỉ số câu) — ghi rõ hạn chế dịch máy trong báo cáo.
