"""Vẽ F1 theo Ratio cho từng dataset từ outputs/summary.csv (S1.19).  Owner: TV4.

  python scripts/evaluate.py && python scripts/plot_tradeoff.py          # -> outputs/figs/f1_vs_ratio_<dataset>.png
  python scripts/plot_tradeoff.py outputs_dev                            # thư mục kết quả khác

Mỗi điểm = 1 phương pháp (dòng của summary.csv). Ratio = token nén / token gốc (nhỏ = nén mạnh),
F1 theo %. Điểm càng gần góc trên-trái càng tốt. Hình rộng 1 cột ACL (3.3 inch), 300 dpi.
"""
import csv
import os
import sys
from collections import defaultdict

import _bootstrap  # noqa: F401  (in tiếng Việt an toàn trên Windows)
import matplotlib

matplotlib.use("Agg")  # không cần màn hình (Kaggle, Colab, máy chủ)
import matplotlib.pyplot as plt  # noqa: E402

root = sys.argv[1] if len(sys.argv) > 1 else "outputs"
pts = defaultdict(list)  # dataset -> [(method, ratio, f1)]
with open(os.path.join(root, "summary.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if r["F1"] and r["Ratio"]:  # bỏ các lần chạy --no-reader (chưa có F1)
            pts[r["dataset"]].append((r["method"], float(r["Ratio"]), float(r["F1"])))

os.makedirs(os.path.join(root, "figs"), exist_ok=True)
for ds, rows in pts.items():
    fig, ax = plt.subplots(figsize=(3.3, 2.6))
    for m, x, y in rows:
        ax.scatter(x, y, s=18)
        ax.annotate(m, (x, y), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("Compression ratio")
    ax.set_ylabel("F1")
    ax.set_title(ds)
    out = os.path.join(root, "figs", f"f1_vs_ratio_{ds}.png")
    fig.tight_layout()
    fig.savefig(out, dpi=300)
    plt.close(fig)
    print("Ghi", out)
