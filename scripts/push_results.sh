#!/usr/bin/env bash
# Commit thư mục outputs/ rồi đẩy lên GitHub (dùng trên Kaggle/Colab, cần biến môi trường GH_TOKEN).
#   bash scripts/push_results.sh "TV1: itercomp musique 500"
#   bash scripts/push_results.sh "TV3: moi truong Kaggle" requirements-kaggle.txt     # đẩy thêm file khác
# Mặc định chỉ đẩy outputs/ (predictions, summary.json, config của từng lần chạy); cache LLM và bảng tổng
# outputs/summary.{md,csv} đã được .gitignore bỏ qua (ai cũng sinh lại được bằng evaluate.py, tránh xung đột).
set -uo pipefail
MSG="${1:-cap nhat ket qua}"
shift || true
EXTRA_PATHS=("$@")
if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then echo "Thư mục hiện tại không phải git repo (cần chạy trong /tmp/lm10)."; exit 1; fi
if [ -z "${GH_TOKEN:-}" ]; then echo "Thiếu GH_TOKEN (Kaggle: Add-ons > Secrets; Colab: biểu tượng chìa khoá)."; exit 1; fi

BRANCH=$(git rev-parse --abbrev-ref HEAD)
CLEAN_URL=$(git remote get-url origin | sed -E 's#https://[^@/]*@#https://#')
AUTH_URL=$(echo "$CLEAN_URL" | sed -E "s#https://#https://x-access-token:${GH_TOKEN}@#")

git add -A outputs
if [ ${#EXTRA_PATHS[@]} -gt 0 ]; then git add -- "${EXTRA_PATHS[@]}"; fi
if git diff --cached --quiet; then echo "Không có kết quả mới để đẩy."; exit 0; fi
git commit -q -m "$MSG"

for attempt in 1 2 3; do
  if git pull -q --rebase --autostash "$AUTH_URL" "$BRANCH" 2>/dev/null && git push -q "$AUTH_URL" "HEAD:${BRANCH}" 2>/dev/null; then
    echo "Đã đẩy lên ${BRANCH}: ${MSG}"
    exit 0
  fi
  git rebase --abort 2>/dev/null || true
  echo "Lần ${attempt} chưa được, thử lại..."; sleep 5
done
echo "Đẩy thất bại. Kiểm tra GH_TOKEN có quyền Contents: Read and write với repo này, hoặc tải outputs/ về máy rồi commit tay."
exit 1
