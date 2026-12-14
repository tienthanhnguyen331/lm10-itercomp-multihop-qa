"""Thống kê dữ liệu cho slide 10–11 và bảng Data trong báo cáo.  Owner: TV2.

  python scripts/data_stats.py data/processed/*.jsonl > docs/data_stats.md
"""
import argparse
from collections import Counter
from statistics import mean

import _bootstrap  # noqa: F401

from lm10.compressors.base import render_context
from lm10.utils import TokenCounter, read_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--tokenizer", default=None, help="HF tokenizer; bỏ trống = đếm regex")
    args = ap.parse_args()
    count = TokenCounter(args.tokenizer)

    print("| Dataset | #mẫu | #đoạn/mẫu | #câu/mẫu | token ngữ cảnh/mẫu | #đoạn vàng/mẫu | Phân bố hop | Loại câu hỏi |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for path in args.files:
        rows = read_jsonl(path)
        if not rows:
            continue
        n_docs = mean(len(r["contexts"]) for r in rows)
        n_sents = mean(sum(len(c["sentences"]) for c in r["contexts"]) for r in rows)
        n_tok = mean(count(render_context(r)) for r in rows)
        n_gold = mean(sum(1 for c in r["contexts"] if c.get("is_supporting")) for r in rows)
        hops = ", ".join(f"{k}: {v}" for k, v in sorted(Counter(r["hops"] for r in rows).items(), key=lambda kv: str(kv[0])))
        types = ", ".join(f"{k}: {v}" for k, v in Counter(r["type"] for r in rows).most_common(4))
        print(f"| {rows[0]['dataset']} | {len(rows)} | {n_docs:.1f} | {n_sents:.1f} | {n_tok:.0f} | {n_gold:.1f} | {hops} | {types} |")


if __name__ == "__main__":
    main()
