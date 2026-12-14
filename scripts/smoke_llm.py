"""Kiểm tra nhanh LLM server: gửi vài câu, in câu trả lời và thời gian.  Owner: TV3.

  python scripts/smoke_llm.py                         # dùng khối `llm` trong configs/default.yaml
  python scripts/smoke_llm.py --set llm.base_url=http://localhost:11434/v1 --set llm.model=qwen2.5:7b-instruct
"""
import argparse
import time

import _bootstrap  # noqa: F401

from lm10.compressors.itercomp import parse_judge
from lm10.llm import build_llm
from lm10.pipeline import load_config
from lm10.utils import fill, load_text

QUESTIONS = [
    "What is the capital of Vietnam? Answer in one word.",
    "Thủ đô của Việt Nam là gì? Trả lời một từ.",
    "Who wrote 'Pride and Prejudice'? Answer only the name.",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/default.yaml")
    ap.add_argument("--set", action="append", default=[])
    args = ap.parse_args()
    cfg = load_config(args.config, args.set)
    cfg["llm"]["cache_path"] = None  # luôn gọi thật
    llm = build_llm(cfg["llm"])
    print("Model:", cfg["llm"].get("model"), "@", cfg["llm"].get("base_url"))

    for q in QUESTIONS:
        t = time.time()
        a = llm.complete(q, max_tokens=16)
        print(f"  [{time.time() - t:5.2f}s] {q}\n          -> {a!r}")

    # Kiểm tra judge có trả JSON parse được không
    prompt = fill(load_text(cfg["prompts"]["judge_en"]),
                  question="In which country was the director of the film 'Silver Harbor' born?",
                  evidence="Title: Silver Harbor\nSilver Harbor is a 2003 drama film directed by Anna Kovac.")
    raw = llm.complete(prompt, max_tokens=160)
    ans, fu, ok = parse_judge(raw)
    print("Judge raw:", raw)
    print(f"Judge parse_ok={ok} answer={ans!r} follow_up={fu!r}  (mong đợi: unanswerable + câu hỏi về nơi sinh Anna Kovac)")


if __name__ == "__main__":
    main()
