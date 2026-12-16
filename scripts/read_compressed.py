"""Pha 2: chạy reader trên ngữ cảnh nén đã lưu (dùng cho LongLLMLingua và mọi lần chạy --no-reader).  Owner: TV3.

Vì sao cần: LongLLMLingua dùng một LM 7B để nén, không vừa GPU cùng lúc với vLLM trên Kaggle T4 x2.
  Pha 1 (TẮT vLLM):  python scripts/run_pipeline.py --method longllmlingua --dataset musique --no-reader
  Pha 2 (BẬT vLLM):  bash scripts/start_vllm.sh llama
                     python scripts/read_compressed.py outputs/musique/longllmlingua --workers 16
Chỉ những dòng chưa có đáp án mới được chạy, nên chạy lại an toàn.
"""
import argparse
import json
import os

import _bootstrap  # noqa: F401

from lm10.pipeline import fill_reader, load_config


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", help="thư mục kết quả, ví dụ outputs/musique/longllmlingua")
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--lang", default=None, help="en | vi (mặc định: vi nếu dataset là vimqa)")
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    cfg = load_config(args.config, args.set)
    pred_path = os.path.join(args.run_dir, "predictions.jsonl")
    lang = args.lang or ("vi" if "vimqa" in args.run_dir else "en")
    summary = fill_reader(cfg, pred_path, lang=lang, workers=args.workers)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in summary.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main()
