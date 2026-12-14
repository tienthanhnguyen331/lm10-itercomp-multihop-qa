"""Pipeline: nén -> reader -> chấm điểm từng mẫu -> ghi predictions.jsonl + summary.json.

Owner: TV1 (tích hợp).

Mỗi lần chạy ghi vào outputs/<dataset>/<tag>/ :
  predictions.jsonl  1 dòng / mẫu (đáp án, độ đo, token, độ trễ, vết vòng lặp, ngữ cảnh nén)
  summary.json       trung bình EM/F1/Ratio/... (thang EM, F1: 0–100)
  config.json        cấu hình thực tế đã dùng (để tái lập)
Chạy lại cùng lệnh sẽ bỏ qua mẫu đã có (resume) — tiện khi Kaggle/Colab bị ngắt.
"""
from __future__ import annotations

import copy
import json
import os
import time
from typing import List, Optional

import yaml

from .compressors import build_compressor
from .compressors.scorer import Scorer, build_scorer
from .llm import LLMClient, build_llm
from .metrics import aggregate, answer_in_context, compression_ratio, evidence_recall, exact_match, f1_score
from .reader import Reader
from .utils import TokenCounter, append_jsonl, read_jsonl, set_seed

NEEDS_SCORER = ("single_pass", "itercomp")


# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
def load_config(path: str, overrides: Optional[List[str]] = None) -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for ov in overrides or []:
        key, _, val = ov.partition("=")
        node = cfg
        parts = key.strip().split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = yaml.safe_load(val)
    return cfg


def resolve_method(cfg: dict, method: str, dataset: str):
    if method not in cfg["methods"]:
        raise KeyError(f"'{method}' không có trong configs -> methods. Có: {list(cfg['methods'])}")
    params = copy.deepcopy(cfg["methods"][method] or {})
    base = params.pop("base", method)
    if params.get("percentile") == "auto":
        params["percentile"] = (cfg.get("percentile_by_dataset") or {}).get(dataset, 90)
    return base, params


# ----------------------------------------------------------------------------
# Runner
# ----------------------------------------------------------------------------
class Runner:
    def __init__(self, cfg: dict, method: str, dataset: str, *, llm: Optional[LLMClient] = None,
                 judge_llm: Optional[LLMClient] = None, scorer: Optional[Scorer] = None, use_reader: bool = True,
                 lang: str = "en"):
        self.cfg, self.method, self.dataset, self.lang = cfg, method, dataset, lang
        self.base, self.params = resolve_method(cfg, method, dataset)
        self.use_reader = use_reader

        self.llm = llm if llm is not None else (build_llm(cfg.get("llm")) if use_reader or self.base == "itercomp" else None)
        self.judge_llm = judge_llm or (build_llm(cfg["judge_llm"]) if cfg.get("judge_llm") else self.llm)
        if self.base in NEEDS_SCORER:
            self.scorer = scorer if scorer is not None else build_scorer(cfg.get("scorer"))
        else:
            self.scorer = None

        prompts = cfg["prompts"]
        self.compressor = build_compressor(
            self.base, self.params, llm=self.judge_llm, scorer=self.scorer, judge_prompt=prompts[f"judge_{lang}"]
        )
        self.reader = Reader(self.llm, prompts[f"reader_{lang}"], max_tokens=cfg.get("reader_max_tokens", 32)) if use_reader else None
        self.count = TokenCounter(cfg.get("tokenizer"))

    def run_one(self, sample: dict) -> dict:
        t0 = time.time()
        res = self.compressor.compress(sample)
        t1 = time.time()
        pred = self.reader.answer(sample["question"], res.text) if self.reader else ""
        t2 = time.time()

        lang = sample.get("lang", self.lang)
        n_raw = self.count(_raw_text(sample))
        n_comp = self.count(res.text)
        row = {
            "id": sample["id"],
            "dataset": sample["dataset"],
            "method": self.method,
            "question": sample["question"],
            "answers": sample["answers"],
            "pred": pred,
            "em": exact_match(pred, sample["answers"], lang) if self.reader else None,
            "f1": f1_score(pred, sample["answers"], lang) if self.reader else None,
            "n_tokens_raw": n_raw,
            "n_tokens_compressed": n_comp,
            "ratio": compression_ratio(n_comp, n_raw),
            "evidence_recall": evidence_recall(sample, res.kept),
            "answer_in_context": answer_in_context(sample["answers"], res.text, lang),
            "n_llm_calls": res.n_llm_calls + (1 if self.reader else 0),
            "iterations": res.info.get("iterations"),
            "stop_reason": res.info.get("stop_reason"),
            "judge_answer": res.info.get("judge_answer"),
            "hops": sample.get("hops"),
            "type": sample.get("type"),
            "latency_compress": round(t1 - t0, 3),
            "latency_read": round(t2 - t1, 3),
            "latency_total": round(t2 - t0, 3),
            "trace": res.info.get("trace"),
            "compressed_context": res.text,
        }
        return row

    def run(self, data_path: str, out_dir: str, limit: Optional[int] = None, verbose: bool = True) -> dict:
        set_seed(self.cfg.get("seed", 42))
        samples = read_jsonl(data_path)
        if limit:
            samples = samples[:limit]
        os.makedirs(out_dir, exist_ok=True)
        pred_path = os.path.join(out_dir, "predictions.jsonl")
        done = {r["id"] for r in read_jsonl(pred_path)} if os.path.exists(pred_path) else set()
        todo = [s for s in samples if s["id"] not in done]
        if verbose:
            print(f"[{self.dataset}/{self.method}] {len(samples)} mẫu, đã có {len(done)}, cần chạy {len(todo)}")

        try:
            from tqdm import tqdm

            it = tqdm(todo, desc=f"{self.dataset}/{self.method}") if verbose else todo
        except ImportError:  # pragma: no cover
            it = todo
        for s in it:
            append_jsonl(pred_path, self.run_one(s))

        wanted = {s["id"] for s in samples}
        rows = [r for r in read_jsonl(pred_path) if r["id"] in wanted]
        summary = {"dataset": self.dataset, "method": self.method, "base": self.base, **aggregate(rows)}
        if not self.reader:
            summary["EM"] = summary["F1"] = None
        with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"method": self.method, "base": self.base, "params": self.params, "dataset": self.dataset,
                       "data_path": data_path, "limit": limit, "llm": self.cfg.get("llm"),
                       "judge_llm": self.cfg.get("judge_llm"), "scorer": self.cfg.get("scorer"),
                       "tokenizer": self.cfg.get("tokenizer"), "seed": self.cfg.get("seed")},
                      f, ensure_ascii=False, indent=2)
        if verbose:
            show = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in summary.items()}
            print(json.dumps(show, ensure_ascii=False))
        return summary


def _raw_text(sample: dict) -> str:
    from .compressors.base import render_context

    return render_context(sample)
