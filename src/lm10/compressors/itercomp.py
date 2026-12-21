"""Tái cài đặt IterCOMP (Yun & Kim, ACL 2026) + biến thể IterCOMP+ của nhóm.

Owner: TV1.  Reviewer: TV3.

Thuật toán (mục 3 bài báo):
  1. Tách mọi tài liệu thành câu-bằng-chứng.
  2. Chấm điểm kép S = λ·S_sem + (1−λ)·S_lex theo truy vấn hiện tại; giữ câu vượt phân vị k.
  3. Gộp câu mới vào tập bằng chứng; LLM phán đoán "đã trả lời được chưa".
  4. Chưa được -> LLM nêu thông tin còn thiếu + sinh 1 câu hỏi phụ = truy vấn vòng sau.
  5. Dừng khi trả lời được hoặc hết max_iter vòng (bài báo: 5). Prompt nén = tập câu đã gom.

Cờ cho ablation / IterCOMP+:
  use_answerability=False -> không dừng sớm theo phán đoán, luôn chạy tới max_iter (ablation)
  expand_neighbors=k      -> thêm k câu lân cận quanh câu được chọn (IterCOMP+ a)
  query_mode="concat"     -> truy vấn = câu hỏi gốc + câu hỏi phụ (IterCOMP+ b)
"""
from __future__ import annotations

import json
import re
from typing import Optional, Tuple

from ..data.schema import flatten_segments
from ..llm import LLMClient
from ..utils import fill, load_text
from .base import CompressionResult, Compressor, render_context
from .baselines import expand, segment_texts, select_by_percentile
from .scorer import Scorer, dual_scores

UNANSWERABLE = {
    "", "unanswerable", "not answerable", "unknown", "none", "n/a", "insufficient", "cannot answer",
    "không trả lời được", "không đủ thông tin", "chưa trả lời được", "chưa đủ thông tin",
}


def parse_judge(text: str) -> Tuple[Optional[str], Optional[str], bool]:
    """Trả về (answer, follow_up_question, parse_ok). Chịu được JSON lẫn chữ thừa / code fence."""
    text = (text or "").strip()
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            return (str(obj.get("answer", "") or "").strip(), str(obj.get("follow_up_question", "") or "").strip(), True)
        except json.JSONDecodeError:
            pass
    a = re.search(r'"answer"\s*:\s*"([^"]*)"', text)
    f = re.search(r'"follow_up_question"\s*:\s*"([^"]*)"', text)
    if a or f:
        return (a.group(1).strip() if a else "", f.group(1).strip() if f else "", True)
    return None, None, False


NEGATIVE_MARKERS = ("unanswerable", "not answerable", "không trả lời được", "chưa trả lời được", "chưa đủ", "không đủ")


def is_answerable(answer: Optional[str]) -> bool:
    if answer is None:
        return False
    a = answer.strip().lower().rstrip(".")
    # "Unanswerable because ..." hay chép nguyên mẫu "answerable or unanswerable" đều tính là CHƯA trả lời được
    return a not in UNANSWERABLE and not any(m in a for m in NEGATIVE_MARKERS)


class IterCOMP(Compressor):
    name = "itercomp"

    def __init__(
        self,
        llm: LLMClient,
        scorer: Scorer,
        prompt_path: str,
        lam: float = 0.6,
        percentile: float = 90,
        max_iter: int = 5,
        use_answerability: bool = True,
        expand_neighbors: int = 0,
        query_mode: str = "followup",
        score_with_title: bool = True,
        judge_max_tokens: int = 160,
    ):
        assert query_mode in ("followup", "concat")
        self.llm, self.scorer = llm, scorer
        self.template = load_text(prompt_path)
        self.lam, self.q, self.max_iter = lam, percentile, max_iter
        self.use_answerability = use_answerability
        self.expand_neighbors, self.query_mode = expand_neighbors, query_mode
        self.score_with_title = score_with_title
        self.judge_max_tokens = judge_max_tokens

    def compress(self, sample) -> CompressionResult:
        question = sample["question"]
        segs = flatten_segments(sample)
        texts = segment_texts(segs, self.score_with_title)
        selected: set = set()
        query = question
        seen_queries = {query.lower()}
        asked_followups = []
        trace, calls, stop = [], 0, "max_iter"
        judge_answer = None

        for it in range(1, self.max_iter + 1):
            scores = dual_scores(self.scorer, query, texts, self.lam, cache_key=sample["id"])
            new = expand(select_by_percentile(scores, self.q), segs, self.expand_neighbors) - selected
            selected |= new
            kept = sorted((segs[i][0], segs[i][1]) for i in selected)
            evidence = render_context(sample, kept)

            if not self.use_answerability and it == self.max_iter:
                trace.append({"iter": it, "query": query, "n_new": len(new), "n_selected": len(selected),
                              "answer": None, "follow_up": None, "parse_ok": True})
                stop = "max_iter"
                break

            prev_text = "\n".join(f"- {q}" for q in asked_followups) if asked_followups else "(none)"
            prompt = fill(self.template, question=question, evidence=evidence, previous_questions=prev_text)
            raw = self.llm.complete(prompt, max_tokens=self.judge_max_tokens)
            calls += 1
            answer, follow_up, ok = parse_judge(raw)
            step = {"iter": it, "query": query, "n_new": len(new), "n_selected": len(selected),
                    "answer": answer, "follow_up": follow_up, "parse_ok": ok}
            trace.append(step)

            if not ok:
                stop = "parse_error"
                break
            if self.use_answerability and is_answerable(answer):
                stop, judge_answer = "answerable", answer
                break
            if not follow_up:
                stop = "no_follow_up"
                break
            if follow_up.lower() in seen_queries:
                stop = "repeated_query"
                break
            seen_queries.add(follow_up.lower())
            asked_followups.append(follow_up)
            query = follow_up if self.query_mode == "followup" else f"{question} {follow_up}"

        kept = sorted((segs[i][0], segs[i][1]) for i in selected)
        return CompressionResult(
            text=render_context(sample, kept),
            kept=kept,
            n_llm_calls=calls,
            info={"iterations": len(trace), "stop_reason": stop, "judge_answer": judge_answer, "trace": trace},
        )
