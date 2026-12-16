"""Đếm lại token bằng tokenizer của reader cho bảng cuối (mặc định khi chạy là đếm xấp xỉ bằng regex).  Owner: TV4.

  python scripts/recount_tokens.py --tokenizer meta-llama/Llama-3.1-8B-Instruct outputs/musique/*/predictions.jsonl
  python scripts/recount_tokens.py --tokenizer Qwen/Qwen2.5-7B-Instruct outputs/vimqa/*/predictions.jsonl

Ghi đè n_tokens_raw, n_tokens_compressed, ratio trong từng file rồi cập nhật summary.json. Không gọi LLM, chạy CPU.
"""
import argparse
import json
import os

import _bootstrap  # noqa: F401

from lm10.compressors.base import render_context
from lm10.metrics import compression_ratio
from lm10.pipeline import load_config, write_summary
from lm10.utils import TokenCounter, read_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--tokenizer", required=True)
    ap.add_argument("--config", default="configs/default.yaml")
    args = ap.parse_args()

    cfg = load_config(args.config)
    count = TokenCounter(args.tokenizer)
    samples_by_ds = {}
    for path in args.files:
        rows = read_jsonl(path)
        if not rows:
            continue
        ds = rows[0]["dataset"]
        if ds not in samples_by_ds:
            samples_by_ds[ds] = {s["id"]: s for s in read_jsonl(cfg["data"][ds])}
        samples = samples_by_ds[ds]
        raw_cache = {}
        for r in rows:
            if r["id"] not in raw_cache:
                raw_cache[r["id"]] = count(render_context(samples[r["id"]]))
            r["n_tokens_raw"] = raw_cache[r["id"]]
            r["n_tokens_compressed"] = count(r.get("compressed_context") or "")
            r["ratio"] = compression_ratio(r["n_tokens_compressed"], r["n_tokens_raw"])
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
        has_reader = any(r.get("em") is not None for r in rows)
        s = write_summary(os.path.dirname(path), rows, ds, rows[0]["method"], rows[0]["method"], has_reader)
        print(f"{path}: Ratio = {s['Ratio']:.3f}, tokens = {s['tokens']:.0f}")


if __name__ == "__main__":
    main()
