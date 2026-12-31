"""Ghi đúng số bước (số đoạn văn vàng) cho ViMQA trong các file kết quả đã có.  Owner: TV2 (D27).

  python scripts/fix_vimqa_hops.py

Trước 31/12, loader gán hops = 2 cho mọi câu ViMQA, trong khi khoảng 1/3 số câu chỉ cần một đoạn văn.
Script chỉ sửa trường `hops` theo file dữ liệu, không đụng tới đáp án hay điểm số. Chạy lại nhiều lần cũng không sao.
"""
import argparse
import glob
import json
import os

import _bootstrap  # noqa: F401

from lm10.pipeline import load_config
from lm10.utils import read_jsonl


def fix(path, hops):
    rows = read_jsonl(path)
    changed = 0
    for r in rows:
        if r["id"] in hops and r.get("hops") != hops[r["id"]]:
            r["hops"] = hops[r["id"]]
            changed += 1
    if changed:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(tmp, path)
    return changed, sum(r["id"] not in hops for r in rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", help="mặc định: data.vimqa trong configs/default.yaml")
    ap.add_argument("--root", default="outputs/vimqa")
    args = ap.parse_args()
    samples = read_jsonl(args.data or load_config("configs/default.yaml")["data"]["vimqa"])
    hops = {s["id"]: len({t for t, _ in s["supporting_facts"]}) or None for s in samples}
    for path in sorted(glob.glob(os.path.join(args.root, "*", "predictions.jsonl"))):
        changed, unknown = fix(path, hops)
        print(f"{path}: sửa {changed} dòng" + (f", {unknown} dòng không có trong dữ liệu" if unknown else ""))


if __name__ == "__main__":
    main()
