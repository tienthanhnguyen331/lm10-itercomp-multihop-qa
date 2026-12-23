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
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Optional

import yaml

from .compressors import build_compressor
from .compressors.scorer import Scorer, build_scorer
from .llm import LLMClient, build_llm
from .metrics import aggregate, answer_in_context, compression_ratio, evidence_recall, exact_match, f1_score
from .reader import Reader
from .utils import TokenCounter, append_jsonl, read_jsonl, set_seed

NEEDS_SCORER = ("single_pass", "itercomp")
NOT_THREAD_SAFE = ("llmlingua2", "longllmlingua", "selective_context")  # nén tuần tự (có lock), reader vẫn chạy song song


# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
def _deep_merge(base: dict, over: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = copy.deepcopy(v)
    return out


def load_config(path: str, overrides: Optional[List[str]] = None) -> dict:
    """Đọc YAML; hỗ trợ `extends: <file khác>` (ví dụ configs/vi.yaml kế thừa configs/default.yaml)."""
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    parent = cfg.pop("extends", None)
    if parent:
        cfg = _deep_merge(load_config(parent), cfg)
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
        use_ans = self.params.get("use_answerability", True)
        judge_key = f"judge_{lang}" if use_ans else f"judge_followup_{lang}"
        judge_prompt = prompts.get(judge_key) or prompts[f"judge_{lang}"]
        params = dict(self.params)
        override = params.pop("judge_prompt", None)  # D19: prompt judge riêng cho từng phương pháp (đường dẫn hoặc khoá trong prompts)
        if override:
            override = override.replace("{lang}", lang)  # D21: một cấu hình dùng cho cả tiếng Anh và tiếng Việt
            self.params["judge_prompt"] = override       # config.json ghi đúng file đã dùng
            judge_prompt = prompts.get(override, override)
        self.compressor = build_compressor(
            self.base, params, llm=self.judge_llm, scorer=self.scorer, judge_prompt=judge_prompt
        )
        self.reader = Reader(self.llm, prompts[f"reader_{lang}"], max_tokens=cfg.get("reader_max_tokens", 32)) if use_reader else None
        self.count = TokenCounter(cfg.get("tokenizer"))
        self._compress_lock = threading.Lock() if self.base in NOT_THREAD_SAFE else None

    def run_one(self, sample: dict) -> dict:
        t0 = time.time()
        if self._compress_lock is not None:
            with self._compress_lock:
                res = self.compressor.compress(sample)
        else:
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

    def run(self, data_path: str, out_dir: str, limit: Optional[int] = None, verbose: bool = True,
            workers: int = 1) -> dict:
        """workers > 1: gửi nhiều mẫu cùng lúc tới LLM server (vLLM tự gộp batch) -> nhanh hơn nhiều lần.
        Kết quả mỗi mẫu không đổi; chỉ thứ tự dòng trong predictions.jsonl có thể khác."""
        set_seed(self.cfg.get("seed", 42))
        samples = read_jsonl(data_path)
        if limit:
            samples = samples[:limit]
        os.makedirs(out_dir, exist_ok=True)
        pred_path = os.path.join(out_dir, "predictions.jsonl")
        done = {r["id"] for r in read_jsonl(pred_path)} if os.path.exists(pred_path) else set()
        todo = [s for s in samples if s["id"] not in done]
        if verbose:
            print(f"[{self.dataset}/{self.method}] {len(samples)} mẫu, đã có {len(done)}, cần chạy {len(todo)}, "
                  f"workers={workers}")

        bar = _progress(len(todo), f"{self.dataset}/{self.method}", verbose)
        t_start = time.time()
        if workers <= 1:
            for s in todo:
                append_jsonl(pred_path, self.run_one(s))
                bar.update(1)
        else:
            with ThreadPoolExecutor(max_workers=workers) as ex:
                futures = [ex.submit(self.run_one, s) for s in todo]
                for fut in as_completed(futures):
                    append_jsonl(pred_path, fut.result())  # ghi từ luồng chính -> không tranh chấp file
                    bar.update(1)
        bar.close()
        wall = time.time() - t_start
        if todo:  # thời gian thực (wall-clock) để ước tính quota GPU; khác sec_per_q (độ trễ từng câu)
            timing = {"time": time.strftime("%Y-%m-%d %H:%M"), "n_new": len(todo), "workers": workers,
                      "wall_sec": round(wall, 1), "wall_sec_per_q": round(wall / len(todo), 3)}
            with open(os.path.join(out_dir, "timing.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(timing) + "\n")
            if verbose:
                print(f"Thời gian thực: {wall / 60:.1f} phút cho {len(todo)} câu = {wall / len(todo):.2f} giây/câu "
                      f"(workers={workers}) -> ghi vào {out_dir}/timing.jsonl")

        wanted = {s["id"] for s in samples}
        rows = [r for r in read_jsonl(pred_path) if r["id"] in wanted]
        summary = write_summary(out_dir, rows, self.dataset, self.method, self.base, has_reader=bool(self.reader))
        with open(os.path.join(out_dir, "config.json"), "w", encoding="utf-8") as f:
            json.dump({"method": self.method, "base": self.base, "params": self.params, "dataset": self.dataset,
                       "data_path": data_path, "limit": limit, "llm": self.cfg.get("llm"),
                       "judge_llm": self.cfg.get("judge_llm"), "scorer": self.cfg.get("scorer"),
                       "tokenizer": self.cfg.get("tokenizer"), "seed": self.cfg.get("seed"), "workers": workers,
                       "prompts": self.cfg.get("prompts")},
                      f, ensure_ascii=False, indent=2)
        if verbose:
            show = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in summary.items()}
            print(json.dumps(show, ensure_ascii=False))
        return summary


def write_summary(out_dir: str, rows: List[dict], dataset: str, method: str, base: str, has_reader: bool = True) -> dict:
    summary = {"dataset": dataset, "method": method, "base": base, **aggregate(rows)}
    if not has_reader:
        summary["EM"] = summary["F1"] = None
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary


def fill_reader(cfg: dict, pred_path: str, lang: str = "en", workers: int = 1, llm: Optional[LLMClient] = None,
                verbose: bool = True) -> dict:
    """Pha 2 cho phương pháp nén nặng (LongLLMLingua...): đọc ngữ cảnh nén đã lưu bằng --no-reader rồi chạy reader.

    Dùng khi model nén và vLLM không vừa cùng lúc trên GPU: pha 1 chạy nén (tắt vLLM), pha 2 bật vLLM rồi gọi hàm này.
    """
    rows = read_jsonl(pred_path)
    llm = llm or build_llm(cfg.get("llm"))
    reader = Reader(llm, cfg["prompts"][f"reader_{lang}"], max_tokens=cfg.get("reader_max_tokens", 32))
    todo = [i for i, r in enumerate(rows) if r.get("em") is None]

    def work(i):
        r = dict(rows[i])
        t = time.time()
        r["pred"] = reader.answer(r["question"], r.get("compressed_context") or "")
        r["latency_read"] = round(time.time() - t, 3)
        r["latency_total"] = round((r.get("latency_compress") or 0) + r["latency_read"], 3)
        r["em"] = exact_match(r["pred"], r["answers"], lang)
        r["f1"] = f1_score(r["pred"], r["answers"], lang)
        r["n_llm_calls"] = (r.get("n_llm_calls") or 0) + 1
        return i, r

    bar = _progress(len(todo), "reader", verbose)
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        for fut in as_completed([ex.submit(work, i) for i in todo]):
            i, r = fut.result()
            rows[i] = r
            bar.update(1)
    bar.close()
    tmp = pred_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    os.replace(tmp, pred_path)
    out_dir = os.path.dirname(pred_path)
    method = rows[0]["method"] if rows else os.path.basename(out_dir)
    dataset = rows[0]["dataset"] if rows else ""
    return write_summary(out_dir, rows, dataset, method, method, has_reader=True)


class _NoBar:
    def update(self, n=1):
        pass

    def close(self):
        pass


def _progress(total: int, desc: str, verbose: bool):
    if not verbose:
        return _NoBar()
    try:
        from tqdm import tqdm

        return tqdm(total=total, desc=desc)
    except ImportError:  # pragma: no cover
        return _NoBar()


def _raw_text(sample: dict) -> str:
    from .compressors.base import render_context

    return render_context(sample)
