"""Chạy 1 phương pháp trên 1 dataset.  Owner: TV1 (dùng chung cả nhóm).

Ví dụ:
  # chạy thử không cần GPU/LLM (scorer TF-IDF + LLM giả) trên 3 mẫu tự tạo
  python scripts/run_pipeline.py --method itercomp --dataset tiny --set llm.type=mock --set scorer.type=tfidf

  # bảng chính
  python scripts/run_pipeline.py --method raw      --dataset musique
  python scripts/run_pipeline.py --method itercomp --dataset musique --limit 50

  # ablation: chỉ semantic
  python scripts/run_pipeline.py --method itercomp --dataset musique --set methods.itercomp.lam=1.0 --tag itercomp_sem_only

  # chỉ đo nén (không gọi reader) — để chỉnh rate của LLMLingua cho khớp Ratio
  python scripts/run_pipeline.py --method llmlingua2 --dataset musique --no-reader --limit 50

  # chạy song song 16 mẫu một lúc (cần LLM server thật, ví dụ vLLM)
  python scripts/run_pipeline.py --method itercomp --dataset musique --workers 16

  # tiếng Việt: dùng configs/vi.yaml (Qwen2.5-7B-Instruct)
  python scripts/run_pipeline.py --config configs/vi.yaml --method itercomp --dataset vimqa --workers 16
"""
import argparse
import os

import _bootstrap  # noqa: F401

from lm10.pipeline import Runner, load_config
from lm10.utils import read_jsonl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--method", required=True)
    ap.add_argument("--dataset", required=True, help="khoá trong configs -> data (musique, 2wiki, hotpotqa, vimqa, tiny)")
    ap.add_argument("--data", help="ghi đè đường dẫn file JSONL")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--tag", help="tên thư mục kết quả (mặc định = tên method)")
    ap.add_argument("--set", action="append", default=[], help="ghi đè config, ví dụ methods.itercomp.lam=1.0")
    ap.add_argument("--no-reader", action="store_true")
    ap.add_argument("--workers", type=int, default=1,
                    help="số mẫu gửi song song tới LLM server; 8–16 trên Kaggle T4 x2 / Colab L4")
    ap.add_argument("--out-root", default="outputs")
    args = ap.parse_args()

    cfg = load_config(args.config, args.set)
    data_path = args.data or cfg["data"][args.dataset]
    first = read_jsonl(data_path)[:1]
    lang = first[0].get("lang", "en") if first else "en"
    out_dir = os.path.join(args.out_root, args.dataset, args.tag or args.method)

    runner = Runner(cfg, args.method, args.dataset, use_reader=not args.no_reader, lang=lang)
    runner.run(data_path, out_dir, limit=args.limit, workers=args.workers)
    print(f"Kết quả: {out_dir}/  — nhớ thêm 1 dòng vào outputs/RESULTS.md")


if __name__ == "__main__":
    main()
