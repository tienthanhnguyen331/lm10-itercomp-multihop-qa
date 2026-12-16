"""Độ đo: EM, F1 (kiểu SQuAD/HotpotQA), Ratio, Evidence recall, Answer-in-context.

Owner: TV4.

- EM / F1: so khớp sau chuẩn hoá, lấy max trên mọi đáp án vàng (đáp án + bí danh).
- Ratio  : token(prompt nén) / token(toàn bộ tài liệu gốc) — càng nhỏ càng nén mạnh.
- Evidence recall: tỉ lệ bằng chứng vàng còn giữ lại sau nén
    * mức câu nếu dataset có supporting_facts (HotpotQA, 2Wiki, ViMQA)
    * mức đoạn nếu chỉ có is_supporting (MuSiQue): đoạn được tính là giữ nếu còn >= 1 câu
- Answer-in-context: đáp án vàng (đã chuẩn hoá) có xuất hiện trong prompt nén hay không;
  dùng được cho cả phương pháp nén mức token (LLMLingua) vốn không có danh sách câu giữ lại.
"""
from __future__ import annotations

import re
import string
import unicodedata
from collections import Counter
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

from .data.schema import gold_doc_indices, gold_sentence_keys

_EN_ARTICLES = re.compile(r"\b(a|an|the)\b", re.UNICODE)


def _remove_punc(text: str) -> str:
    return "".join(
        ch for ch in text if ch not in string.punctuation and not unicodedata.category(ch).startswith("P")
    )


def normalize_answer(s: str, lang: str = "en") -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = _remove_punc(s)
    if lang == "en":
        s = _EN_ARTICLES.sub(" ", s)
    return " ".join(s.split())


def exact_match(pred: str, golds: Sequence[str], lang: str = "en") -> float:
    p = normalize_answer(pred, lang)
    return float(any(p == normalize_answer(g, lang) for g in golds))


def _f1_single(pred: str, gold: str, lang: str) -> float:
    p, g = normalize_answer(pred, lang), normalize_answer(gold, lang)
    # Quy tắc của HotpotQA: yes/no/noanswer phải khớp tuyệt đối (ViMQA dùng "đúng" / "không")
    special = {"yes", "no", "noanswer", "đúng", "có", "không"}
    if (p in special or g in special) and p != g:
        return 0.0
    pt, gt = p.split(), g.split()
    if not pt or not gt:
        return float(pt == gt)
    common = Counter(pt) & Counter(gt)
    same = sum(common.values())
    if same == 0:
        return 0.0
    prec, rec = same / len(pt), same / len(gt)
    return 2 * prec * rec / (prec + rec)


def f1_score(pred: str, golds: Sequence[str], lang: str = "en") -> float:
    return max((_f1_single(pred, g, lang) for g in golds), default=0.0)


def compression_ratio(n_compressed: int, n_raw: int) -> float:
    return n_compressed / n_raw if n_raw else 0.0


def evidence_recall(sample: dict, kept: Optional[Iterable[Tuple[int, int]]]) -> Optional[float]:
    """kept = danh sách (doc_idx, sent_idx) mà compressor giữ lại; None nếu không áp dụng."""
    if kept is None:
        return None
    kept = {tuple(k) for k in kept}
    sent_gold = gold_sentence_keys(sample)
    if sent_gold:
        return len(sent_gold & kept) / len(sent_gold)
    doc_gold = gold_doc_indices(sample)
    if not doc_gold:
        return None
    kept_docs = {d for d, _ in kept}
    return len(doc_gold & kept_docs) / len(doc_gold)


def answer_in_context(answers: Sequence[str], context: str, lang: str = "en") -> float:
    ctx = " " + normalize_answer(context, lang) + " "
    return float(any(" " + normalize_answer(a, lang) + " " in ctx for a in answers if normalize_answer(a, lang)))


def mean(xs: List[float]) -> Optional[float]:
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def aggregate(rows: List[dict]) -> Dict[str, Optional[float]]:
    """Gom các dòng predictions.jsonl thành 1 dòng tổng hợp (EM/F1 theo thang 0–100)."""
    if not rows:
        return {"n": 0}
    m = lambda k: mean([r.get(k) for r in rows])  # noqa: E731
    pct = lambda x: None if x is None else 100 * x  # noqa: E731  (chạy --no-reader thì chưa có EM/F1)
    out = {
        "n": len(rows),
        "EM": pct(m("em")),
        "F1": pct(m("f1")),
        "Ratio": m("ratio"),
        "tokens": m("n_tokens_compressed"),
        "EvRecall": m("evidence_recall"),
        "AnsInCtx": m("answer_in_context"),
        "llm_calls": m("n_llm_calls"),
        "iterations": m("iterations"),
        "sec_per_q": m("latency_total"),
    }
    return out
