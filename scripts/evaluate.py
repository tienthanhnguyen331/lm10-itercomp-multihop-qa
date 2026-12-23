"""Gom mọi outputs/<dataset>/<method>/predictions.jsonl thành bảng kết quả.  Owner: TV4.

  python scripts/evaluate.py                      # bảng chính -> outputs/summary.md + summary.csv
  python scripts/evaluate.py --by-hops            # thêm bảng F1 theo số hop (MuSiQue: 2/3/4-hop)
  python scripts/evaluate.py --datasets musique   # lọc dataset
  python scripts/evaluate.py --plot               # vẽ thêm biểu đồ F1 theo Ratio -> outputs/figs/
"""
import argparse
import csv
import glob
import os
from collections import defaultdict

import _bootstrap  # noqa: F401

from lm10.metrics import aggregate
from lm10.utils import read_jsonl

ORDER = ["oracle", "raw", "single_pass", "selective_context", "llmlingua2", "longllmlingua", "itercomp", "itercomp_plus_v2", "itercomp_plus"]
COLS = ["n", "EM", "F1", "Ratio", "tokens", "EvRecall", "AnsInCtx", "llm_calls", "iterations", "sec_per_q"]


def fmt(v, k):
    if v is None:
        return "–"
    if k in ("EM", "F1"):
        return f"{v:.2f}"
    if k in ("Ratio", "EvRecall", "AnsInCtx"):
        return f"{v:.3f}"
    if k == "n":
        return str(v)
    return f"{v:.1f}" if k == "tokens" else f"{v:.2f}"


def method_key(m):
    return (ORDER.index(m) if m in ORDER else len(ORDER), m)


def plot_f1_vs_ratio(csv_rows, out_dir):
    """Vẽ F1 theo Ratio cho từng dataset ra PNG (1 cột ACL, 300 dpi)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pts = defaultdict(list)
    for r in csv_rows:
        if r.get("F1") is not None and r.get("Ratio") is not None:
            pts[r["dataset"]].append((r["method"], float(r["Ratio"]), float(r["F1"])))

    if not pts:
        return []
    os.makedirs(out_dir, exist_ok=True)
    written = []
    for ds, rows in sorted(pts.items()):
        fig, ax = plt.subplots(figsize=(3.3, 2.6))
        for m, x, y in rows:
            ax.scatter(x, y, s=22)
            ax.annotate(m, (x, y), fontsize=7, xytext=(3, 3), textcoords="offset points")
        ax.set_xlabel("Compression ratio")
        ax.set_ylabel("F1")
        ax.set_title(ds)
        ax.grid(True, linestyle="--", alpha=0.4)
        out = os.path.join(out_dir, f"f1_vs_ratio_{ds}.png")
        fig.tight_layout()
        fig.savefig(out, dpi=300)
        plt.close(fig)
        print("Ghi", out)
        written.append(out)
    return written


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs")
    ap.add_argument("--datasets", nargs="*")
    ap.add_argument("--by-hops", action="store_true")
    ap.add_argument("--plot", action="store_true", help="Vẽ biểu đồ F1 theo Ratio ra <root>/figs/")
    args = ap.parse_args()

    runs = defaultdict(dict)  # dataset -> method -> rows
    for path in sorted(glob.glob(os.path.join(args.root, "*", "*", "predictions.jsonl"))):
        ds, method = path.split(os.sep)[-3], path.split(os.sep)[-2]
        if args.datasets and ds not in args.datasets:
            continue
        runs[ds][method] = read_jsonl(path)
    if not runs:
        print("Chưa có predictions.jsonl nào trong", args.root)
        return

    lines, csv_rows = [], []
    for ds in sorted(runs):
        lines += [f"### {ds}", "", "| Method | " + " | ".join(COLS) + " |", "| --- " * (len(COLS) + 1) + "|"]
        for m in sorted(runs[ds], key=method_key):
            agg = aggregate(runs[ds][m])
            if all(r.get("em") is None for r in runs[ds][m]):
                agg["EM"] = agg["F1"] = None
            lines.append(f"| {m} | " + " | ".join(fmt(agg.get(k), k) for k in COLS) + " |")
            csv_rows.append({"dataset": ds, "method": m, **{k: agg.get(k) for k in COLS}})
        lines.append("")

        if args.by_hops:
            hop_vals = sorted({r.get("hops") for rows in runs[ds].values() for r in rows if r.get("hops")})
            if len(hop_vals) > 1:
                lines += [f"F1 theo số hop — {ds}", "", "| Method | " + " | ".join(f"{h}-hop (n)" for h in hop_vals) + " |",
                          "| --- " * (len(hop_vals) + 1) + "|"]
                for m in sorted(runs[ds], key=method_key):
                    cells = []
                    for h in hop_vals:
                        sub = [r for r in runs[ds][m] if r.get("hops") == h and r.get("f1") is not None]
                        cells.append(f"{100 * sum(r['f1'] for r in sub) / len(sub):.2f} ({len(sub)})" if sub else "–")
                    lines.append(f"| {m} | " + " | ".join(cells) + " |")
                lines.append("")

    text = "\n".join(lines)
    print(text)
    with open(os.path.join(args.root, "summary.md"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    with open(os.path.join(args.root, "summary.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["dataset", "method"] + COLS)
        w.writeheader()
        w.writerows(csv_rows)
    if args.plot:
        plot_f1_vs_ratio(csv_rows, os.path.join(args.root, "figs"))


if __name__ == "__main__":
    main()
