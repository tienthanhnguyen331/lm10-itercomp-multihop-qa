# Chạy trên Kaggle / Colab — owner: TV3

Dùng **một notebook chung** cho mọi việc: `notebooks/lm10_run.ipynb` (chạy được cả trên Kaggle lẫn Colab).
Hướng dẫn từng bước cho từng người nằm ở tab "Hướng dẫn từng bước" của tài liệu kế hoạch.

## Cài đặt một lần

| | Kaggle (cả 4 người) | Colab Pro (TV1) |
| --- | --- | --- |
| Mở notebook | kaggle.com/code → New Notebook → File → Import Notebook → chọn `lm10_run.ipynb` | colab.research.google.com → File → Upload notebook |
| GPU | Settings → Accelerator → **GPU T4 x2** (cần xác minh số điện thoại) | Runtime → Change runtime type → **L4** (A100 nếu có) |
| Internet | Settings → Internet → **On** | có sẵn |
| Secrets | Add-ons → Secrets → thêm `HF_TOKEN`, `GH_TOKEN`, tích chọn cho notebook | biểu tượng chìa khoá → thêm `HF_TOKEN`, `GH_TOKEN`, bật Notebook access |

`HF_TOKEN`: token Read của Hugging Face, tài khoản đã được duyệt dùng `meta-llama/Llama-3.1-8B-Instruct`.
`GH_TOKEN`: token GitHub để clone repo private và đẩy `outputs/`.
- Chủ repo (TV1): fine-grained token, Resource owner = chính mình, Only select repositories = repo nhóm, quyền Contents: Read and write.
- Thành viên được mời (TV2–TV4): fine-grained token không chọn được repo thuộc tài khoản cá nhân của người khác,
  nên tạo token **classic**, chỉ tích scope `repo`, Expiration = 31/12/2026, xoá token sau khi nộp bài.
Mỗi người dùng token của chính mình; không gửi token qua Zalo, không dán vào code.

## Mỗi lần chạy

1. Ô 1: sửa `MEMBER`, `MODEL` (`llama` / `qwen` / `None`), `EXTRA`.
2. Ô 7: dán lệnh của bước đang làm.
3. Run All. Ô 7 tự đẩy `outputs/` lên GitHub sau **mỗi** lệnh; ô 8 đẩy lần cuối + sao lưu; ô 9 tắt vLLM → **tắt phiên**.
4. Mỗi lần chạy ghi thêm `outputs/<dataset>/<tag>/timing.jsonl` (thời gian thực, giây/câu) để ước tính quota GPU.

Chạy dài (trên 1 giờ) trên Kaggle: bấm **Save Version → Save & Run All** để chạy nền (tối đa 12 giờ/phiên), không cần mở tab.

## Các script hạ tầng

| Script | Việc |
| --- | --- |
| `scripts/start_vllm.sh llama\|qwen\|stop` | Bật/tắt vLLM; tự chọn float16 + 2 GPU trên T4 x2, bfloat16 + 1 GPU trên L4/A100 |
| `scripts/run_pipeline.py ... --workers 16` | Gửi 16 mẫu song song tới vLLM (nhanh hơn nhiều so với chạy tuần tự) |
| `scripts/read_compressed.py <thư mục>` | Pha 2 cho LongLLMLingua: chạy reader trên ngữ cảnh nén đã lưu |
| `scripts/push_results.sh "<ghi chú>" [file khác...]` | Commit `outputs/` (và các file liệt kê thêm) rồi đẩy lên GitHub, tự rebase khi bạn khác vừa đẩy |

Không đủ VRAM: `VLLM_GPU_UTIL=0.75 VLLM_MAX_LEN=4096 bash scripts/start_vllm.sh llama`.
Máy cá nhân có GPU: có thể dùng Ollama (`ollama pull qwen2.5:7b-instruct`) với
`--set llm.base_url=http://localhost:11434/v1 --set llm.model=qwen2.5:7b-instruct`, nhưng kết quả chính phải chạy bằng vLLM cho đồng nhất.
