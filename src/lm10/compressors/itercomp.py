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
  novelty=rho (> 0)       -> từ vòng 2, chỉ lấy ceil(rho * m1) câu CHƯA chọn có điểm cao nhất theo câu hỏi phụ
                             (m1 = số câu neo ở vòng 1) thay cho ngưỡng phân vị trên mọi câu (IterCOMP+ v2, D19)
Cờ kiểm tra cài đặt lại (D27), mặc định là lựa chọn của nhóm:
  normalize=False         -> bỏ min-max, cộng thẳng hai điểm gốc như công thức trong bài báo (D4)
  score_with_title=False  -> chấm điểm riêng câu, không ghép tiêu đề tài liệu (D5)
  inclusive=True          -> giữ câu có điểm >= phân vị k thay vì > (D6)

Chỗ trống dùng được trong prompt judge: {question} {evidence} {previous_questions} (các câu hỏi phụ đã hỏi)
và {candidate_titles} (tiêu đề các đoạn chưa có câu nào được chọn) — D19.
"""
from __future__ import annotations

import json
import math
import re
from typing import Optional, Tuple

from ..data.schema import flatten_segments
from ..llm import LLMClient
from ..utils import fill, load_text
from .base import CompressionResult, Compressor, render_context
from .baselines import cache_key, expand, segment_texts, select_by_percentile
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


def top_unselected(scores, selected, m: int) -> set:
    """m câu CHƯA chọn có điểm cao nhất (hoà điểm: chỉ số nhỏ trước để kết quả ổn định)."""
    cand = sorted((i for i in range(len(scores)) if i not in selected), key=lambda i: (-scores[i], i))
    return set(cand[: max(0, m)])


def candidate_titles(segs, selected) -> str:
    """Tiêu đề (mỗi dòng một tiêu đề) của các đoạn chưa có câu nào được chọn; "(none)" nếu đã chạm hết."""
    have = {segs[i][0] for i in selected}
    seen, lines = set(), []
    for di, _, title, _ in segs:
        if di not in have and di not in seen:
            seen.add(di)
            lines.append(f"- {title}")
    return "\n".join(lines) if lines else "(none)"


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
        novelty: float = 0.0,
        normalize: bool = True,
        inclusive: bool = False,
    ):
        assert query_mode in ("followup", "concat")
        assert novelty >= 0
        self.llm, self.scorer = llm, scorer
        self.template = load_text(prompt_path)
        self.lam, self.q, self.max_iter = lam, percentile, max_iter
        self.use_answerability = use_answerability
        self.expand_neighbors, self.query_mode = expand_neighbors, query_mode
        self.score_with_title = score_with_title
        self.judge_max_tokens = judge_max_tokens
        self.novelty = novelty
        self.normalize, self.inclusive = normalize, inclusive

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
        m_anchor = 0  # số câu neo ở vòng 1 (chỉ dùng khi novelty > 0)
        key = cache_key(sample, self.score_with_title)

        for it in range(1, self.max_iter + 1):
            scores = dual_scores(self.scorer, query, texts, self.lam, cache_key=key, normalize=self.normalize)
            if self.novelty > 0 and it > 1:
                picked = top_unselected(scores, selected, max(1, math.ceil(self.novelty * m_anchor)))
            else:
                picked = select_by_percentile(scores, self.q, self.inclusive)
                if it == 1:
                    m_anchor = len(picked)
            new = expand(picked, segs, self.expand_neighbors) - selected
            selected |= new
            kept = sorted((segs[i][0], segs[i][1]) for i in selected)
            evidence = render_context(sample, kept)

            if not self.use_answerability and it == self.max_iter:
                trace.append({"iter": it, "query": query, "n_new": len(new), "n_selected": len(selected),
                              "n_picked": len(picked), "answer": None, "follow_up": None, "parse_ok": True})
                stop = "max_iter"
                break

            prev_text = "\n".join(f"- {q}" for q in asked_followups) if asked_followups else "(none)"
            prompt = fill(self.template, question=question, evidence=evidence, previous_questions=prev_text,
                          candidate_titles=candidate_titles(segs, selected))
            raw = self.llm.complete(prompt, max_tokens=self.judge_max_tokens)
            calls += 1
            answer, follow_up, ok = parse_judge(raw)
            step = {"iter": it, "query": query, "n_new": len(new), "n_selected": len(selected),
                    "n_picked": len(picked), "answer": answer, "follow_up": follow_up, "parse_ok": ok}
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
