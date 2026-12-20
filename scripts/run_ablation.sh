#!/usr/bin/env bash
# Chạy toàn bộ ablation của IterCOMP trên 1 dataset (mặc định MuSiQue).  Owner: TV4.
#   bash scripts/start_vllm.sh llama
#   bash scripts/run_ablation.sh musique 16          # dataset, số workers
# Mỗi cấu hình ghi vào outputs/<dataset>/<tag>/ và tự resume nếu phiên bị ngắt — chỉ cần chạy lại đúng lệnh.
# Cấu hình gốc (λ = 0.6, k = 90, 5 vòng) là outputs/<dataset>/itercomp/ do TV1 chạy; Single-pass do TV3 chạy.
set -uo pipefail
DS="${1:-musique}"
W="${2:-16}"
LIMIT="${LIMIT:-}"   # ví dụ LIMIT=50 để chạy thử
EXTRA="${EXTRA:-}"   # tham số thêm, ví dụ chạy thử không GPU: EXTRA="--set llm.type=mock --set scorer.type=tfidf"
OUT_ROOT="${OUT_ROOT:-outputs}"

run() {
  echo ">>> $*"
  if [ -n "$LIMIT" ]; then
    python scripts/run_pipeline.py --dataset "$DS" --workers "$W" --out-root "$OUT_ROOT" --limit "$LIMIT" $EXTRA "$@"
  else
    python scripts/run_pipeline.py --dataset "$DS" --workers "$W" --out-root "$OUT_ROOT" $EXTRA "$@"
  fi
  # có GH_TOKEN (Kaggle/Colab) -> đẩy kết quả sau từng cấu hình, phiên bị ngắt cũng không mất
  if [ -n "${GH_TOKEN:-}" ]; then bash scripts/push_results.sh "ablation $DS: $*" || true; fi
}

# (1) bỏ phán đoán answerability: luôn chạy đủ số vòng
run --method itercomp_no_judge
# (2) chỉ điểm ngữ nghĩa / chỉ điểm từ vựng
run --method itercomp --set methods.itercomp.lam=1.0 --tag abl_sem_only
run --method itercomp --set methods.itercomp.lam=0.0 --tag abl_lex_only
# (3) ngưỡng phân vị k (k = 90 là cấu hình gốc)
for K in 80 85 95; do
  run --method itercomp --set methods.itercomp.percentile=$K --tag abl_k$K
done
# (4) số vòng tối đa (5 là cấu hình gốc)
for T in 1 2 3; do
  run --method itercomp --set methods.itercomp.max_iter=$T --tag abl_iter$T
done

python scripts/evaluate.py --root "$OUT_ROOT" --datasets "$DS" --by-hops --plot
