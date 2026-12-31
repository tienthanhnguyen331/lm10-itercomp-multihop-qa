"""Single-pass ở cùng mức token với một lượt chạy khác (mặc định là IterCOMP+).  Owner: TV3 (D27).

  python scripts/match_single_pass.py --dataset musique --workers 16
  python scripts/match_single_pass.py --config configs/vi.yaml --dataset vimqa --workers 16

Câu hỏi cần trả lời: nếu được giữ nhiều token ngang IterCOMP+ nhưng chỉ lọc MỘT lần thì F1 có bằng không?
Cách chọn k chỉ nhìn Ratio, không nhìn F1:
  1. Chấm điểm mọi câu theo câu hỏi gốc, mỗi mẫu một lần.
  2. Thử k = 95, 94, ... và tính Ratio trung bình của Single-pass.
  3. Lấy k LỚN NHẤT có Ratio >= Ratio của lượt đích, tức Single-pass không bao giờ bị thiệt token.
  4. Chạy reader với k đó, ghi vào outputs/<dataset>/single_pass_matched/ (k nằm trong match.json và config.json).
"""
import argparse
import json
import os

import _bootstrap  # noqa: F401

from lm10.compressors.base import render_context
from lm10.compressors.baselines import cache_key, segment_texts, select_by_percentile
from lm10.compressors.scorer import build_scorer, dual_scores
from lm10.data.schema import flatten_segments
from lm10.pipeline import Runner, load_config, resolve_method
from lm10.utils import TokenCounter, read_jsonl


def score_samples(samples, scorer, params):
    with_title = params.get("score_with_title", True)
    out = []
    for s in samples:
        segs = flatten_segments(s)
        scores = dual_scores(scorer, s["question"], segment_texts(segs, with_title), params.get("lam", 0.6),
                             cache_key=cache_key(s, with_title), normalize=params.get("normalize", True))
        out.append((s, segs, scores))
    return out


def mean_ratio(scored, k, count, raw_tokens):
    total = 0.0
    for s, segs, scores in scored:
        kept = sorted((segs[i][0], segs[i][1]) for i in select_by_percentile(scores, k))
        total += count(render_context(s, kept)) / raw_tokens[s["id"]]
    return total / len(scored)


def largest_k(scored, goal, count, raw_tokens, k_max=95, k_min=10):
    """k nguyên lớn nhất mà Single-pass giữ ít nhất `goal` phần token."""
    for k in range(k_max, k_min - 1, -1):
        ratio = mean_ratio(scored, k, count, raw_tokens)
        if ratio >= goal:
            return k, ratio
    raise SystemExit(f"Ngay cả k = {k_min} vẫn giữ ít token hơn lượt đích (Ratio đích {goal:.3f}).")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--target", default="itercomp_plus_v2", help="lượt chạy cần khớp mức token")
    ap.add_argument("--tag", default="single_pass_matched")
    ap.add_argument("--data", help="ghi đè đường dẫn file JSONL")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out-root", default="outputs")
    args = ap.parse_args()

    cfg = load_config(args.config, args.set)
    data_path = args.data or cfg["data"][args.dataset]
    samples = read_jsonl(data_path)
    target_dir = os.path.join(args.out_root, args.dataset, args.target)
    target = {r["id"]: r for r in read_jsonl(os.path.join(target_dir, "predictions.jsonl"))}
    missing = sum(s["id"] not in target for s in samples)
    if missing:
        raise SystemExit(f"{target_dir} còn thiếu {missing}/{len(samples)} câu. Chạy xong lượt đó rồi mới chạy lệnh này.")

    count = TokenCounter(cfg.get("tokenizer"))
    raw_tokens = {s["id"]: count(render_context(s)) for s in samples}
    goal = sum(count(target[s["id"]]["compressed_context"]) / raw_tokens[s["id"]] for s in samples) / len(samples)
    scorer = build_scorer(cfg.get("scorer"))
    _, params = resolve_method(cfg, "single_pass", args.dataset)
    print(f"[{args.dataset}] {args.target} giữ {goal:.4f} token. Đang chấm điểm {len(samples)} mẫu để tìm k...")
    k, ratio = largest_k(score_samples(samples, scorer, params), goal, count, raw_tokens)
    print(f"[{args.dataset}] chọn k = {k}: Single-pass giữ {ratio:.4f} token (>= {goal:.4f})")

    out_dir = os.path.join(args.out_root, args.dataset, args.tag)
    note = os.path.join(out_dir, "match.json")
    if os.path.exists(note):
        old = json.load(open(note, encoding="utf-8"))
        if old["k"] != k:
            raise SystemExit(f"{out_dir} đã có kết quả với k = {old['k']}, khác k = {k}. Đổi --tag hoặc xoá thư mục đó.")
    os.makedirs(out_dir, exist_ok=True)
    with open(note, "w", encoding="utf-8") as f:
        json.dump({"target": args.target, "target_ratio": goal, "k": k, "ratio": ratio}, f, indent=2)

    cfg["methods"]["single_pass"]["percentile"] = k
    runner = Runner(cfg, "single_pass", args.dataset, scorer=scorer, lang=samples[0].get("lang", "en"))
    runner.run(data_path, out_dir, workers=args.workers)


if __name__ == "__main__":
    main()
