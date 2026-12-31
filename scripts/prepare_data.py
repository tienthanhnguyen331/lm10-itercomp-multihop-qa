"""Chuyển dữ liệu gốc -> JSONL thống nhất + lấy mẫu con cố định.  Owner: TV2.

Ví dụ:
  python scripts/prepare_data.py --dataset hotpotqa --input data/raw/hotpot_dev_distractor_v1.json --n 500
  python scripts/prepare_data.py --dataset 2wiki    --input data/raw/2wiki/dev.json --n 500
  python scripts/prepare_data.py --dataset musique  --input data/raw/musique_ans_v1.0_dev.jsonl --n 500

  # ViMQA: tải thẳng từ Hugging Face (công khai, không cần đăng ký)
  python scripts/prepare_data.py --dataset vimqa --hf nguyenlab/vimqa --hf-split validation --n 300
  # Cả split (D27), đồng thời kiểm tra 300 câu đã dùng trước đây vẫn nằm trong đó và giống từng chữ
  python scripts/prepare_data.py --dataset vimqa --hf nguyenlab/vimqa --n 0 \
      --output data/processed/vimqa_dev_full.jsonl --check-against data/processed/vimqa_dev300.jsonl
Đầu ra mặc định: data/processed/<dataset>_dev<n>.jsonl và <...>.ids.txt (danh sách id để mọi người dùng chung).
"""
import argparse
import os
import sys
from collections import Counter

import _bootstrap  # noqa: F401

from lm10.data import load_dataset, sample_subset
from lm10.utils import read_jsonl, write_jsonl


def download_hf(name: str, split: str, config: str = None) -> str:
    """Tải 1 split từ Hugging Face về data/raw/ dạng JSONL rồi trả đường dẫn."""
    from datasets import load_dataset as hf_load  # pip install datasets

    ds = hf_load(name, config, split=split) if config else hf_load(name, split=split)
    path = os.path.join("data", "raw", f"{name.replace('/', '__')}_{config or 'default'}_{split}.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ds.to_json(path, force_ascii=False)
    print(f"Tải {name} [{config or 'default'}/{split}]: {len(ds)} mẫu -> {path}")
    return path


def download(name: str, split: str, config: str = None) -> str:
    """Tải bằng `datasets`; nếu thư viện này không dùng được trên Kaggle thì lấy thẳng file bằng huggingface_hub."""
    try:
        return download_hf(name, split, config)
    except Exception as e:  # noqa: BLE001
        print("  không tải được bằng datasets:", repr(e)[:200])
        from make_tune_split import hub_download_raw

        return hub_download_raw(name, split, config, exclude=() if config else ("gold",))


def check_against(samples, path):
    """Mọi mẫu trong `path` phải có mặt trong samples với cùng câu hỏi, đáp án, ngữ cảnh và bằng chứng."""
    now = {s["id"]: s for s in samples}
    if len(now) != len(samples):
        raise SystemExit(f"Dữ liệu tải về có id trùng lặp ({len(samples)} dòng, {len(now)} id). Không ghi file.")
    old = read_jsonl(path)
    bad = [s["id"] for s in old if s["id"] not in now
           or any(now[s["id"]][k] != s[k] for k in ("question", "answers", "contexts", "supporting_facts"))]
    if bad:
        raise SystemExit(f"{len(bad)}/{len(old)} mẫu trong {path} không khớp dữ liệu vừa tải (ví dụ {bad[:3]}). "
                         "Phiên bản dữ liệu đã đổi, không ghi file.")
    print(f"  {len(old)} mẫu của {path} có đủ và giống từng chữ")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=["hotpotqa", "2wiki", "musique", "vimqa"])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--input", help="file gốc đã tải về máy")
    src.add_argument("--hf", help="tên dataset trên Hugging Face, ví dụ nguyenlab/vimqa")
    ap.add_argument("--hf-split", default="validation")
    ap.add_argument("--hf-config", default=None)
    ap.add_argument("--output")
    ap.add_argument("--n", type=int, default=500, help="số mẫu lấy ra; 0 = lấy hết")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--check-against", help="file JSONL cũ: dừng lại nếu có mẫu nào không khớp dữ liệu vừa đọc")
    args = ap.parse_args()

    path = args.input or download(args.hf, args.hf_split, args.hf_config)
    samples = load_dataset(args.dataset, path)
    sub = sample_subset(samples, args.n, args.seed)
    if args.check_against:
        check_against(sub, args.check_against)
    out = args.output or f"data/processed/{args.dataset}_dev{len(sub)}.jsonl"
    write_jsonl(out, sub)
    with open(os.path.splitext(out)[0] + ".ids.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(s["id"] for s in sub) + "\n")

    print(f"{args.dataset}: {len(samples)} mẫu gốc -> {len(sub)} mẫu, ghi {out}")
    print("  hops:", dict(sorted(Counter(s["hops"] for s in sub).items(), key=lambda kv: str(kv[0]))))
    print("  type:", dict(Counter(s["type"] for s in sub).most_common(8)))
    print("  số đoạn / mẫu:", Counter(len(s["contexts"]) for s in sub).most_common(3))


if __name__ == "__main__":
    main()
