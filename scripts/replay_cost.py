"""Đo CHÍNH XÁC số token đầu vào LLM phải đọc cho mỗi câu hỏi (judge + reader), không gọi LLM.  Owner: TV1 (D27).

  python scripts/replay_cost.py --datasets musique 2wiki hotpotqa --tokenizer meta-llama/Llama-3.1-8B-Instruct
  python scripts/replay_cost.py --datasets vimqa --tokenizer Qwen/Qwen2.5-7B-Instruct

predictions.jsonl lưu câu trả lời của judge ở từng vòng nhưng không lưu prompt. Script chạy lại đúng code IterCOMP với các
câu trả lời đã lưu, nhờ đó dựng lại từng prompt để đếm token. Cột same_context là tỉ lệ câu mà ngữ cảnh dựng lại trùng
từng chữ với ngữ cảnh đã lưu, tức cũng là phép thử xem kết quả có tái lập được không.
Cần bge-m3. Ghi outputs/cost_<dataset>.csv. Không tính phần khung hội thoại (chat template) và token đầu ra.
"""
import argparse
import csv
import json
import os

import _bootstrap  # noqa: F401

from lm10.compressors.scorer import build_scorer
from lm10.pipeline import Runner, load_config
from lm10.utils import TokenCounter, fill, load_text, read_jsonl

METHODS = ["raw", "single_pass", "single_pass_matched", "llmlingua2", "longllmlingua", "itercomp", "itercomp_history",
           "itercomp_no_judge_nohistory", "itercomp_no_judge", "itercomp_plus_v2", "itercomp_raw_scores",
           "itercomp_literal", "itercomp_plus_v2_raw_scores"]
COLS = ["dataset", "method", "n", "llm_calls", "reader_tokens", "judge_tokens", "total_tokens", "vs_raw", "same_context",
        "tokenizer"]


class ReplayLLM:
    """Trả lại lần lượt các câu trả lời judge đã lưu trong trace và giữ lại prompt."""

    def __init__(self, trace):
        self.replies = ["" if not s.get("parse_ok", True) else
                        json.dumps({"answer": s.get("answer") or "", "follow_up_question": s.get("follow_up") or ""},
                                   ensure_ascii=False) for s in trace]
        self.prompts = []

    def complete(self, prompt, max_tokens=None):
        self.prompts.append(prompt)
        return self.replies[len(self.prompts) - 1]


class SampleScorer:
    """Nhớ điểm trong phạm vi một mẫu: vòng 1 của mọi lượt chạy dùng chung câu hỏi gốc nên chỉ cần chấm một lần."""

    def __init__(self, scorer):
        self.scorer, self.memo = scorer, {}

    def scores(self, query, segments, cache_key=None):
        if (query, cache_key) not in self.memo:
            self.memo[(query, cache_key)] = self.scorer.scores(query, segments, cache_key=cache_key)
        return self.memo[(query, cache_key)]


def compressor_of(run_dir, cfg, dataset, scorer, lang):
    """Dựng lại đúng compressor từ config.json của lượt chạy; None nếu lượt đó không gọi judge."""
    with open(os.path.join(run_dir, "config.json"), encoding="utf-8") as f:
        saved = json.load(f)
    if saved["base"] != "itercomp":
        return None
    run_cfg = dict(cfg, prompts={**cfg["prompts"], **(saved.get("prompts") or {})},
                   methods={"run": {"base": "itercomp", **saved["params"]}})
    return Runner(run_cfg, "run", dataset, llm=ReplayLLM([]), scorer=scorer, use_reader=False, lang=lang).compressor


def measure(dataset, methods, cfg, scorer, count, root):
    samples = read_jsonl(cfg["data"][dataset])
    lang = samples[0].get("lang", "en")
    reader = load_text(cfg["prompts"][f"reader_{lang}"])
    memo = SampleScorer(scorer)
    runs = {}
    for m in methods:
        run_dir = os.path.join(root, dataset, m)
        if os.path.exists(os.path.join(run_dir, "predictions.jsonl")):
            rows = {r["id"]: r for r in read_jsonl(os.path.join(run_dir, "predictions.jsonl"))}
            runs[m] = {"rows": rows, "comp": compressor_of(run_dir, cfg, dataset, memo, lang),
                       "n": 0, "calls": 0, "reader": 0, "judge": 0, "same": 0}
    for s in samples:
        memo.memo.clear()
        for run in runs.values():
            r = run["rows"].get(s["id"])
            if r is None:
                continue
            run["n"] += 1
            run["calls"] += r["n_llm_calls"]
            run["reader"] += count(fill(reader, question=s["question"], context=r["compressed_context"]))
            if run["comp"] is not None:
                run["comp"].llm = ReplayLLM(r["trace"])
                run["same"] += run["comp"].compress(s).text == r["compressed_context"]
                run["judge"] += sum(count(p) for p in run["comp"].llm.prompts)
    raw = runs.get("raw")
    base = raw["reader"] / raw["n"] if raw and raw["n"] else None
    out = []
    for m, run in runs.items():
        n = run["n"]
        if not n:
            continue
        total = (run["reader"] + run["judge"]) / n
        out.append({"dataset": dataset, "method": m, "n": n, "llm_calls": round(run["calls"] / n, 2),
                    "reader_tokens": round(run["reader"] / n, 1), "judge_tokens": round(run["judge"] / n, 1),
                    "total_tokens": round(total, 1), "vs_raw": round(total / base, 3) if base else "",
                    "same_context": round(run["same"] / n, 4) if run["comp"] is not None else "",
                    "tokenizer": count.name})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", nargs="+", required=True)
    ap.add_argument("--tokenizer", default=None, help="tokenizer của reader; bỏ trống = đếm xấp xỉ bằng regex")
    ap.add_argument("--methods", nargs="*", default=METHODS)
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--root", default="outputs")
    args = ap.parse_args()

    cfg = load_config(args.config, args.set)
    scorer, count = build_scorer(cfg.get("scorer")), TokenCounter(args.tokenizer)
    for ds in args.datasets:
        rows = measure(ds, args.methods, cfg, scorer, count, args.root)
        path = os.path.join(args.root, f"cost_{ds}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS)
            w.writeheader()
            w.writerows(rows)
        print(f"\n{ds} -> {path}")
        for r in rows:
            print(f"  {r['method']:<28} n={r['n']:<5} LLM {r['llm_calls']:<5} reader {r['reader_tokens']:<8} "
                  f"judge {r['judge_tokens']:<8} tổng {r['total_tokens']:<8} = {r['vs_raw']} lần Raw"
                  + (f" | dựng lại trùng {r['same_context']:.1%}" if r["same_context"] != "" else ""))
            if r["same_context"] != "" and r["same_context"] < 0.95:
                print("    CẢNH BÁO: dưới 95% câu dựng lại trùng ngữ cảnh đã lưu, kiểm tra lại dữ liệu hoặc model bge-m3.")


if __name__ == "__main__":
    main()
