"""Vẽ F1 theo lượng token giữ lại (S1.19).  Owner: TV4.

  python scripts/evaluate.py && python scripts/plot_tradeoff.py          # -> outputs/figs/
  python scripts/plot_tradeoff.py outputs_dev                            # thư mục kết quả khác
  cp outputs/figs/f1_at_budget.png report/figs/                          # hình trong báo cáo (Appendix D)

- f1_vs_ratio_<dataset>.png: mỗi điểm = 1 phương pháp (dòng của summary.csv, do evaluate.py ghi). Chưa có summary.csv thì bỏ qua.
- f1_at_budget.png: hình trong báo cáo, đọc thẳng từ predictions.jsonl của bốn bộ dữ liệu. Trên mỗi đường chỉ đổi ngưỡng k;
  vạch đứng là khoảng cách giữa IterCOMP+ và một lượt lọc giữ ít nhất bằng số token (paired bootstrap, D27 mục C).
Hình rộng đúng bằng chỗ đặt trong bài (1 cột 3.3 inch, cả trang 6.3 inch) để chữ không bị co lại.
"""
import csv
import os
import sys
from collections import defaultdict

import _bootstrap  # noqa: F401  (in tiếng Việt an toàn trên Windows)
import matplotlib

matplotlib.use("Agg")  # không cần màn hình (Kaggle, Colab, máy chủ)
import matplotlib.pyplot as plt  # noqa: E402
from make_tables import DS_NAMES, has, run_dir  # noqa: E402
from matplotlib.ticker import MaxNLocator, MultipleLocator  # noqa: E402
from significance import load, paired_bootstrap  # noqa: E402

from lm10.metrics import aggregate  # noqa: E402
from lm10.utils import read_jsonl  # noqa: E402

# mỗi đường: các lần chạy chỉ khác nhau ở k, từ chặt đến lỏng
ITERCOMP_LINE = {"musique": ["abl_k95", "itercomp", "abl_k85", "abl_k80"],
                 "2wiki": ["itercomp", "abl_k80", "abl_k75", "abl_k70", "abl_k65"],
                 "hotpotqa": ["itercomp", "abl_k85", "abl_k80"], "vimqa": ["itercomp", "abl_k85"]}
SINGLE_LINE = ["single_pass", "single_pass_matched"]
PLUS = "itercomp_plus_v2"
BLUE, ORANGE, GREY = "#0072B2", "#B34E00", "#555555"


def scatter_by_dataset(root):
    pts = defaultdict(list)  # dataset -> [(method, ratio, f1)]
    with open(os.path.join(root, "summary.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["F1"] and r["Ratio"]:  # bỏ các lần chạy --no-reader (chưa có F1)
                pts[r["dataset"]].append((r["method"], float(r["Ratio"]), float(r["F1"])))
    for ds, rows in pts.items():
        fig, ax = plt.subplots(figsize=(3.3, 2.6))
        for m, x, y in rows:
            ax.scatter(x, y, s=18)
            ax.annotate(m, (x, y), fontsize=7, xytext=(3, 3), textcoords="offset points")
        ax.set_xlabel("Compression ratio")
        ax.set_ylabel("F1")
        ax.set_title(ds)
        fig.tight_layout()
        yield f"f1_vs_ratio_{ds}.png", fig


def budget_figure(root, span=20):
    """Bốn ô cùng trải `span` điểm F1 nên độ cao giữa các ô so được với nhau. Trả về None nếu còn thiếu lần chạy."""
    runs = {ds: [*ITERCOMP_LINE[ds], *SINGLE_LINE, PLUS, "raw"] for ds in DS_NAMES}
    if not all(has(root, ds, m) for ds in runs for m in runs[ds]):
        return None
    # STIXGeneral đi kèm matplotlib và giống Times của bài, nên máy nào vẽ lại cũng ra cùng một hình
    style = {"font.family": "STIXGeneral", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "axes.titlelocation": "left",
             "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 9, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7}
    with plt.rc_context(style):
        fig, axes = plt.subplots(1, 4, figsize=(6.3, 2.0), layout="constrained")
        for ax, ds in zip(axes, DS_NAMES):
            at = {}
            for m in runs[ds]:
                a = aggregate(read_jsonl(os.path.join(run_dir(root, ds, m), "predictions.jsonl")))
                at[m] = (100 * a["Ratio"], a["F1"])
            ax.axhline(at["raw"][1], color=GREY, lw=0.9, ls=(0, (1.2, 1.8)), zorder=1, label="Raw (full context)")
            ax.plot(*zip(*(at[m] for m in SINGLE_LINE)), color=GREY, lw=1.1, ls=(0, (5, 2)), marker="o", ms=4, mfc="white", zorder=2, label="Single-pass")
            ax.plot(*zip(*(at[m] for m in ITERCOMP_LINE[ds])), color=BLUE, lw=1.3, marker="s", ms=3.8, zorder=3, label="IterCOMP")
            (x0, y0), (x1, y1) = at[SINGLE_LINE[-1]], at[PLUS]
            ax.plot([x1, x1], [y0, y1], color=ORANGE, lw=0.9, zorder=2)
            ax.plot(x1, y1, color=ORANGE, marker="D", ms=6, ls="none", zorder=4, label="IterCOMP+ (ours)")
            gap = paired_bootstrap(load(run_dir(root, ds, SINGLE_LINE[-1]), "f1"), load(run_dir(root, ds, PLUS), "f1"))
            ax.annotate(f"{100 * gap['diff']:+.1f}\n[{100 * gap['lo']:.1f}, {100 * gap['hi']:.1f}]", (x1, y1), xytext=(-6, 2), textcoords="offset points",
                        ha="right", va="top" if y1 - y0 > 4 else "bottom", fontsize=8, color=ORANGE, linespacing=1.0)
            ys = [y for _, y in at.values()]
            low = round((min(ys) + max(ys) - span) / 2)
            ax.set_ylim(low, low + span)
            ax.margins(x=0.1)
            ax.yaxis.set_major_locator(MultipleLocator(5))
            ax.xaxis.set_major_locator(MaxNLocator(5, integer=True, steps=[1, 2, 5, 10]))
            ax.set_title(DS_NAMES[ds])
        axes[0].set_ylabel("F1")
        fig.supxlabel("Context kept (% of tokens)", fontsize=9)
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles[::-1], labels[::-1], loc="outside upper center", ncols=4, frameon=False, handlelength=2.4, columnspacing=1.6)
    return fig


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "outputs"
    os.makedirs(os.path.join(root, "figs"), exist_ok=True)
    figs = list(scatter_by_dataset(root)) if os.path.exists(os.path.join(root, "summary.csv")) else []
    budget = budget_figure(root)
    for name, fig in figs + ([("f1_at_budget.png", budget)] if budget else []):
        out = os.path.join(root, "figs", name)
        fig.savefig(out, dpi=400 if name == "f1_at_budget.png" else 300)
        plt.close(fig)
        print("Ghi", out)


if __name__ == "__main__":
    main()
