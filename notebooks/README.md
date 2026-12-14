# Chạy trên Kaggle / Colab — owner: TV3

## A. Tự host model bằng vLLM (khuyến nghị, giống bài báo dùng LLaMA-3-8B)

```bash
pip install -q vllm
git clone <repo-của-nhóm> && cd DACK-NLP && pip install -q -r requirements.txt

# Llama-3.1-8B-Instruct là gated model: chấp nhận license trên Hugging Face rồi đăng nhập
huggingface-cli login --token $HF_TOKEN

# GPU T4 không hỗ trợ bf16 -> --dtype half. Kaggle 2×T4: thêm --tensor-parallel-size 2.
# Chừa VRAM cho bge-m3 (scorer) bằng --gpu-memory-utilization 0.8
nohup vllm serve meta-llama/Llama-3.1-8B-Instruct --dtype half --max-model-len 8192 \
      --gpu-memory-utilization 0.8 --tensor-parallel-size 2 > vllm.log 2>&1 &
sleep 120 && tail vllm.log
python scripts/smoke_llm.py
```

Không đủ VRAM: dùng bản lượng tử hoá (AWQ/GPTQ) của cùng model, hoặc `Qwen/Qwen2.5-7B-Instruct` (không gated,
tiếng Việt tốt hơn). Đổi model thì sửa `llm.model` trong `configs/default.yaml` và ghi vào `docs/decisions.md`.

## B. Máy cá nhân có GPU: Ollama

```bash
ollama pull qwen2.5:7b-instruct
python scripts/smoke_llm.py --set llm.base_url=http://localhost:11434/v1 --set llm.model=qwen2.5:7b-instruct
```

## C. Không có GPU: API OpenAI-compatible

Đặt `llm.base_url`, `llm.model` theo nhà cung cấp và export API key vào biến trong `llm.api_key_env`
(không ghi key vào file). Báo TV1 trước để chốt ngân sách; cache SQLite giúp không trả tiền hai lần cho cùng prompt.

## Mẹo tiết kiệm quota

- Chạy `--limit 50` để kiểm tra trước khi chạy 500 mẫu.
- Lưu `outputs/.cache/llm_cache.sqlite` lên Kaggle Dataset / Google Drive để phiên sau dùng lại.
- Pipeline tự resume: phiên bị ngắt thì chạy lại đúng lệnh cũ.
- Notebook demo cuối kỳ (việc 3.8) đặt trong thư mục này: `demo.ipynb`, chạy lại được từ đầu trên Colab.
