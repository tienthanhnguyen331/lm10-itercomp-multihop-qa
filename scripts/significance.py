"""Kiểm định ý nghĩa bằng paired bootstrap giữa 1 phương pháp gốc và các phương pháp khác.  Owner: TV4.

  python scripts/significance.py outputs/musique/raw outputs/musique/itercomp outputs/musique/llmlingua2
  python scripts/significance.py outputs/musique/itercomp outputs/musique/abl_sem_only --metric em

Chỉ so trên các câu hỏi CÓ MẶT Ở CẢ HAI lần chạy (ghép theo id). Ghi kết quả vào outputs/significance.md.
Cách đọc: khoảng tin cậy 95% của chênh lệch không chứa 0 -> chênh lệch có ý nghĩa ở mức 5%.
"""
import argparse
import os
import random

import _bootstrap  # noqa: F401

from lm10.utils import read_jsonl


def load(run_dir, metric):
    rows = read_jsonl(os.path.join(run_dir, "predictions.jsonl"))
    return {r["id"]: float(r[metric]) for r in rows if r.get(metric) is not None}


def paired_bootstrap(a, b, n_boot=10000, seed=42):
    ids = sorted(set(a) & set(b))
    diffs = [b[i] - a[i] for i in ids]
    n = len(diffs)
    if n == 0:
        return None
    try:
        import numpy as np

        rng = np.random.default_rng(seed)
        d = np.asarray(diffs)
        means = []
        for start in range(0, n_boot, 500):  # chia khối cho đỡ tốn RAM
            k = min(500, n_boot - start)
            means.extend(d[rng.integers(0, n, size=(k, n))].mean(axis=1).tolist())
    except ImportError:  # pragma: no cover
        rng = random.Random(seed)
        means = [sum(diffs[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot)]
    means.sort()
    lo, hi = means[int(0.025 * n_boot)], means[int(0.975 * n_boot) - 1]
    p = 2 * min(sum(m <= 0 for m in means), sum(m >= 0 for m in means)) / n_boot
    return {"n": n, "diff": sum(diffs) / n, "lo": lo, "hi": hi, "p": min(p, 1.0)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base", help="thư mục kết quả của phương pháp gốc (ví dụ outputs/musique/raw)")
    ap.add_argument("others", nargs="+", help="các thư mục kết quả cần so với gốc")
    ap.add_argument("--metric", default="f1", choices=["f1", "em", "ratio", "evidence_recall", "answer_in_context"])
    ap.add_argument("--n-boot", type=int, default=10000)
    ap.add_argument("--out", default="outputs/significance.md")
    args = ap.parse_args()

    scale = 100 if args.metric in ("f1", "em") else 1
    a = load(args.base, args.metric)
    lines = [f"Paired bootstrap ({args.n_boot} lần), độ đo {args.metric}, gốc = `{args.base}`", "",
             "| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |", "| --- | --- | --- | --- | --- | --- |"]
    for other in args.others:
        r = paired_bootstrap(a, load(other, args.metric), args.n_boot)
        if r is None:
            lines.append(f"| `{other}` | 0 | – | – | – | không có id chung |")
            continue
        sig = "có" if (r["lo"] > 0 or r["hi"] < 0) else "không"
        lines.append(f"| `{other}` | {r['n']} | {scale * r['diff']:+.2f} | [{scale * r['lo']:+.2f}, {scale * r['hi']:+.2f}] "
                     f"| {r['p']:.4f} | {sig} |")
    text = "\n".join(lines)
    print(text)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "a", encoding="utf-8") as f:
        f.write(text + "\n\n")


if __name__ == "__main__":
    main()
