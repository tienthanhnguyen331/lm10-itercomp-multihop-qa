#!/usr/bin/env bash
# Chạy thang IterCOMP+ v2 trên tập tinh chỉnh (D19, D20): đẩy kết quả sau từng lượt, cuối cùng lập bảng.  Owner: TV1.
#   bash scripts/start_vllm.sh llama
#   bash scripts/run_tune_ladder.sh 16             # số workers
# Kết quả: outputs/tune/<dataset>/<tag>/ và outputs/tune/REPORT.md.
# Bị ngắt thì chạy lại đúng lệnh này: câu nào đã có kết quả sẽ được bỏ qua.
# Chạy thử không GPU: LIMIT=3 OUT_ROOT=/tmp/tune EXTRA="--set llm.type=mock --set scorer.type=tfidf" bash scripts/run_tune_ladder.sh 2
set -uo pipefail
W="${1:-16}"
LIMIT="${LIMIT:-}"
EXTRA="${EXTRA:-}"
OUT_ROOT="${OUT_ROOT:-outputs/tune}"
MUSIQUE="${MUSIQUE:-data/processed/musique_tune300.jsonl}"
HOTPOTQA="${HOTPOTQA:-data/processed/hotpotqa_tune200.jsonl}"
FAILED=()

for f in "$MUSIQUE" "$HOTPOTQA"; do
  if [ ! -s "$f" ]; then echo "Thiếu $f: git pull, hoặc tạo bằng scripts/make_tune_split.py."; exit 1; fi
done

run() {  # run <tag> <tham số của run_pipeline.py...>
  local tag="$1" ds data
  shift
  for ds in musique hotpotqa; do
    if [ "$ds" = musique ]; then data="$MUSIQUE"; else data="$HOTPOTQA"; fi
    echo ">>> $tag / $ds ($(date +%H:%M))"
    if ! python scripts/run_pipeline.py --dataset "$ds" --data "$data" --out-root "$OUT_ROOT" --tag "$tag" \
        --workers "$W" ${LIMIT:+--limit "$LIMIT"} $EXTRA "$@"; then
      echo "!!! LỆNH LỖI: $tag / $ds (chạy tiếp lượt sau)"
      FAILED+=("$tag/$ds")
    fi
    # có GH_TOKEN (Kaggle/Colab) -> đẩy ngay, phiên bị ngắt cũng không mất lượt đã xong
    if [ -n "${GH_TOKEN:-}" ]; then bash scripts/push_results.sh "TV1: tune $tag $ds (D20)" || true; fi
  done
}

# xếp theo ưu tiên: sau 4 lượt đầu đã so được bậc +T với IterCOMP ở cùng mức token
run itercomp     --method itercomp
run itercomp_k85 --method itercomp --set methods.itercomp.percentile=85
run plus_SJT     --method plus_SJT
run itercomp_k80 --method itercomp --set methods.itercomp.percentile=80
run plus_S       --method plus_S
run plus_SJTV    --method plus_SJTV
run plus_SJ      --method plus_SJ

python scripts/tune_report.py --root "$OUT_ROOT" || FAILED+=("tune_report")
if [ -n "${GH_TOKEN:-}" ]; then bash scripts/push_results.sh "TV1: tune report (D20)" || FAILED+=("đẩy lên GitHub"); fi

# thoát với mã lỗi để ô notebook báo đỏ và ô tự tắt máy (nếu có) không chạy
if [ ${#FAILED[@]} -gt 0 ]; then echo "!!! LỆNH LỖI: ${FAILED[*]}"; exit 1; fi
echo "XONG: 14 lượt chạy và bảng tổng hợp, không có lỗi."
