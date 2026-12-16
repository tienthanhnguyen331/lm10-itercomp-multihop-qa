#!/usr/bin/env bash
# Khởi động vLLM (OpenAI-compatible, cổng 8000) ở chế độ nền rồi chờ tới khi sẵn sàng.  Owner: TV3.
#   bash scripts/start_vllm.sh llama      # meta-llama/Llama-3.1-8B-Instruct  (tiếng Anh, giống dòng model của bài gốc)
#   bash scripts/start_vllm.sh qwen       # Qwen/Qwen2.5-7B-Instruct          (tiếng Việt)
#   bash scripts/start_vllm.sh stop       # tắt vLLM (để chạy LongLLMLingua pha 1, hoặc trước khi tắt phiên)
# Tự chọn cấu hình theo GPU: Kaggle T4 x2 -> float16, tensor-parallel 2; Colab L4/A100 -> bfloat16, 1 GPU.
# Ghi đè nếu cần: VLLM_GPU_UTIL=0.75 VLLM_MAX_LEN=4096 bash scripts/start_vllm.sh llama
set -uo pipefail
CHOICE="${1:-llama}"
PORT="${2:-8000}"
mkdir -p logs

if [ "$CHOICE" = "stop" ]; then
  pkill -f "vllm serve" && echo "Đã tắt vLLM" || echo "vLLM không chạy"
  exit 0
fi

case "$CHOICE" in
  llama) MODEL="meta-llama/Llama-3.1-8B-Instruct" ;;
  qwen)  MODEL="Qwen/Qwen2.5-7B-Instruct" ;;
  *)     MODEL="$CHOICE" ;;
esac

if curl -sf "http://localhost:${PORT}/v1/models" >/dev/null 2>&1; then
  echo "vLLM đã chạy sẵn ở cổng ${PORT}:"; curl -s "http://localhost:${PORT}/v1/models"; echo
  exit 0
fi

NGPU=$(nvidia-smi -L 2>/dev/null | wc -l)
GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader 2>/dev/null | head -1)
if [ "$NGPU" -eq 0 ]; then echo "Không thấy GPU. Kaggle: Settings > Accelerator > GPU T4 x2. Colab: Runtime > Change runtime type."; exit 1; fi

if echo "$GPU_NAME" | grep -qiE "T4|P100|V100"; then DTYPE=float16; else DTYPE=bfloat16; fi
if [ "$NGPU" -ge 2 ] && echo "$GPU_NAME" | grep -qiE "T4"; then TP=2; else TP=1; fi
if echo "$GPU_NAME" | grep -qi "L4"; then DEF_UTIL=0.88; else DEF_UTIL=0.80; fi
UTIL="${VLLM_GPU_UTIL:-$DEF_UTIL}"   # phần VRAM còn lại để chạy bge-m3 (IterCOMP, Single-pass)
MAXLEN="${VLLM_MAX_LEN:-8192}"

echo "GPU: ${NGPU} x ${GPU_NAME} | model ${MODEL} | dtype ${DTYPE} | TP ${TP} | util ${UTIL} | max-len ${MAXLEN}"
nohup vllm serve "$MODEL" --dtype "$DTYPE" --tensor-parallel-size "$TP" \
  --max-model-len "$MAXLEN" --gpu-memory-utilization "$UTIL" --port "$PORT" > logs/vllm.log 2>&1 &
echo $! > logs/vllm.pid

for i in $(seq 1 240); do
  if curl -sf "http://localhost:${PORT}/v1/models" >/dev/null 2>&1; then
    echo "vLLM sẵn sàng sau khoảng $((i * 5)) giây (log: logs/vllm.log)"
    exit 0
  fi
  if ! kill -0 "$(cat logs/vllm.pid)" 2>/dev/null; then
    echo "vLLM đã dừng giữa chừng. 40 dòng cuối của logs/vllm.log:"; tail -40 logs/vllm.log; exit 1
  fi
  sleep 5
done
echo "Sau 20 phút vẫn chưa sẵn sàng. 40 dòng cuối của logs/vllm.log:"; tail -40 logs/vllm.log; exit 1
