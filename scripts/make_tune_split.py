"""Tạo tập TINH CHỈNH (tune split) rời hoàn toàn với tập đánh giá.  Owner: TV1 (D19).

Thiết kế IterCOMP+ v2 được chọn trên tập này; chỉ phương án thắng mới chạy trên tập đánh giá 500 câu
(data/processed/*_dev500.*), để số liệu báo cáo không bị "chọn theo kết quả".

  python scripts/make_tune_split.py --dataset musique  --n 300    # tự tải MuSiQue dev (Hugging Face)
  python scripts/make_tune_split.py --dataset hotpotqa --n 200    # tự tải HotpotQA dev distractor (trang chính thức, dự phòng Hugging Face)
  python scripts/make_tune_split.py --dataset musique --input data/raw/musique_ans_v1.0_dev.jsonl --n 300   # dùng file có sẵn

Đầu ra: data/processed/<dataset>_tune<n>.jsonl + .ids.txt, và bản sao ids ở outputs/tune/ (để đẩy lên GitHub).
Đảm bảo: không id nào của tập tinh chỉnh nằm trong data/processed/<dataset>_dev*.ids.txt (mọi tập đánh giá).
"""
import argparse
import glob
import json
import os
import sys
from collections import Counter

import _bootstrap  # noqa: F401

from lm10.data import load_dataset, sample_subset
from lm10.utils import write_jsonl

HOTPOT_URL = "http://curtis.ml.cmu.edu/datasets/hotpot/hotpot_dev_distractor_v1.json"
HF_SOURCES = {  # (tên dataset, config, split), thử lần lượt
    "musique": [("dgslibisey/MuSiQue", None, "validation"), ("bdsaglam/musique", "answerable", "validation")],
    "hotpotqa": [("hotpotqa/hotpot_qa", "distractor", "validation")],
}


def read_ids(path):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def build_tune_split(samples, exclude_ids, n, seed):
    """Lấy n mẫu cố định theo seed từ phần dữ liệu CÒN LẠI sau khi loại exclude_ids.

    Trả về (tập con, kích thước phần còn lại). Luôn kiểm tra lại: không giao với exclude_ids.
    """
    exclude = set(exclude_ids)
    pool = [s for s in samples if s["id"] not in exclude]
    if n <= 0 or n >= len(pool):
        raise ValueError(f"Không đủ mẫu: cần {n}, phần còn lại sau khi loại {len(exclude)} id đánh giá chỉ có {len(pool)}")
    sub = sample_subset(pool, n, seed)
    assert len(sub) == n and not ({s["id"] for s in sub} & exclude), "tập tinh chỉnh giao với tập đánh giá"
    return sub, len(pool)


def _data_rows(path):
    """Đọc 1 file dữ liệu tải từ Hugging Face (.parquet / .jsonl / .json) thành danh sách dict thuần Python."""
    if path.lower().endswith(".parquet"):
        import pyarrow.parquet as pq

        return pq.read_table(path).to_pylist()
    from lm10.data.loaders import _read_any

    return _read_any(path)


def hub_download_raw(repo_id, split="validation", config=None, exclude=()):
    """Dự phòng khi thư viện `datasets` không dùng được (vLLM ghim huggingface-hub khác phiên bản):
    lấy thẳng file dữ liệu của split bằng huggingface_hub rồi gộp thành 1 file JSONL trong data/raw/."""
    from huggingface_hub import HfApi, hf_hub_download

    files = HfApi().list_repo_files(repo_id, repo_type="dataset")
    data_files = [f for f in files if f.lower().endswith((".parquet", ".jsonl", ".json"))
                  and not any(x in f.lower() for x in exclude)]  # exclude: file của config khác trong cùng dataset
    cands = []
    for key in (split, "valid", "dev"):
        cands = [f for f in data_files if key in os.path.basename(f).lower()]
        if config:
            cands = [f for f in cands if config.lower() in f.lower()] or cands
        if cands:
            break
    if not cands:
        raise FileNotFoundError(f"{repo_id}: không thấy file split '{split}' trong {len(files)} file của dataset")
    path = os.path.join("data", "raw", f"{repo_id.replace('/', '__')}_{config or 'default'}_{split}.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = 0
    with open(path, "w", encoding="utf-8") as out:
        for f in sorted(cands):
            for row in _data_rows(hf_hub_download(repo_id, f, repo_type="dataset")):
                out.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
                n += 1
    print(f"Tải {repo_id} [{config or 'default'}/{split}] bằng huggingface_hub: {n} mẫu từ {len(cands)} file -> {path}")
    return path


def fetch_raw(dataset, input_path=None):
    """Trả về đường dẫn file dữ liệu gốc; tự tải nếu chưa có."""
    if input_path:
        return input_path
    from prepare_data import download_hf  # cùng scripts/; import trễ để test không cần `datasets`

    if dataset == "hotpotqa":
        path = "data/raw/hotpot_dev_distractor_v1.json"
        if os.path.exists(path):
            return path
        try:
            import urllib.request

            os.makedirs("data/raw", exist_ok=True)
            print(f"Tải {HOTPOT_URL} ...")
            urllib.request.urlretrieve(HOTPOT_URL, path + ".part")
            os.replace(path + ".part", path)
            return path
        except Exception as e:  # noqa: BLE001
            print("  không tải được từ trang chính thức:", repr(e)[:200])
    for name, config, split in HF_SOURCES.get(dataset, []):
        for how, get in (("datasets", download_hf), ("huggingface_hub", hub_download_raw)):
            try:
                return get(name, split, config)
            except Exception as e:  # noqa: BLE001
                print(f"  không tải được {name} bằng {how}:", repr(e)[:200])
    raise SystemExit("Không tải được dữ liệu gốc. Tải tay rồi chạy lại với --input <file> (xem data/README.md), "
                     "hoặc chạy lệnh này trên máy cá nhân (pip install datasets) rồi commit data/processed/*_tune*.")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=["musique", "hotpotqa", "2wiki", "vimqa"])
    ap.add_argument("--input", help="file gốc đã tải về (bỏ trống: tự tải)")
    ap.add_argument("--eval-ids", help="file id của tập đánh giá cần loại (mặc định: mọi data/processed/<dataset>_dev*.ids.txt)")
    ap.add_argument("--n", type=int, required=True, help="số mẫu của tập tinh chỉnh")
    ap.add_argument("--seed", type=int, default=7, help="khác seed 42 của tập đánh giá")
    ap.add_argument("--output")
    ap.add_argument("--ids-copy-dir", default="outputs/tune", help="nơi chép thêm file ids để đẩy lên GitHub ('' = không chép)")
    args = ap.parse_args()

    eval_files = [args.eval_ids] if args.eval_ids else sorted(glob.glob(f"data/processed/{args.dataset}_dev*.ids.txt"))
    if not eval_files:
        raise SystemExit(f"Không thấy file id đánh giá data/processed/{args.dataset}_dev*.ids.txt — git pull chưa?")
    eval_ids = set()
    for f in eval_files:
        eval_ids |= set(read_ids(f))

    path = fetch_raw(args.dataset, args.input)
    samples = load_dataset(args.dataset, path)
    have = {s["id"] for s in samples}
    print(f"Dữ liệu gốc: {len(samples)} mẫu; id đánh giá cần loại: {len(eval_ids)} (từ {', '.join(eval_files)})")
    if eval_ids - have:
        print(f"  CẢNH BÁO: {len(eval_ids - have)} id đánh giá không có trong dữ liệu gốc này (khác phiên bản?). Vẫn loại các id còn lại.")
    dev500 = f"data/processed/{args.dataset}_dev500.ids.txt"
    if os.path.exists(dev500) and not args.eval_ids:
        same = [s["id"] for s in sample_subset(samples, 500, 42)] == read_ids(dev500)
        print("  Thứ tự dữ liệu gốc khớp lúc tạo tập 500 (seed 42):", "có" if same else "KHÔNG (không ảnh hưởng việc loại id)")

    sub, pool = build_tune_split(samples, eval_ids, args.n, args.seed)
    out = args.output or f"data/processed/{args.dataset}_tune{len(sub)}.jsonl"
    write_jsonl(out, sub)
    ids_path = os.path.splitext(out)[0] + ".ids.txt"
    ids_text = "\n".join(s["id"] for s in sub) + "\n"
    with open(ids_path, "w", encoding="utf-8") as f:
        f.write(ids_text)
    if args.ids_copy_dir:
        os.makedirs(args.ids_copy_dir, exist_ok=True)
        with open(os.path.join(args.ids_copy_dir, os.path.basename(ids_path)), "w", encoding="utf-8") as f:
            f.write(ids_text)

    print(f"{args.dataset}: lấy {len(sub)} mẫu tinh chỉnh từ {pool} mẫu còn lại (seed {args.seed}); giao với tập đánh giá = 0")
    print(f"  ghi {out} và {ids_path}")
    print("  hops:", dict(sorted(Counter(s["hops"] for s in sub).items(), key=lambda kv: str(kv[0]))))
    print("  type:", dict(Counter(s["type"] for s in sub).most_common(8)))


if __name__ == "__main__":
    main()
