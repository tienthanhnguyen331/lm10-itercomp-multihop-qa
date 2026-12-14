"""Schema dữ liệu thống nhất cho mọi dataset (HotpotQA, 2Wiki, MuSiQue, ViMQA).

Owner: TV2. Mọi loader phải trả về đúng dạng này để compressor/metrics dùng chung.

Một mẫu (1 dòng JSONL):
{
  "id": "5a8b57f25542995d1e6f1371",
  "dataset": "hotpotqa" | "2wiki" | "musique" | "vimqa",
  "lang": "en" | "vi",
  "question": "...",
  "answers": ["đáp án chính", "bí danh 1", ...],
  "contexts": [                       # đúng thứ tự trong dataset gốc
     {"title": "...", "sentences": ["câu 0", "câu 1", ...], "is_supporting": true}
  ],
  "supporting_facts": [["title", 0], ...],   # mức câu; [] nếu dataset chỉ có mức đoạn
  "hops": 2,                                  # số bước suy luận (None nếu không rõ)
  "type": "bridge" | "comparison" | ...       # loại câu hỏi (None nếu không có)
}
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

REQUIRED_KEYS = ("id", "dataset", "lang", "question", "answers", "contexts")


def make_sample(
    *,
    id: str,
    dataset: str,
    lang: str,
    question: str,
    answers: List[str],
    contexts: List[Dict[str, Any]],
    supporting_facts: Optional[List[List[Any]]] = None,
    hops: Optional[int] = None,
    type: Optional[str] = None,
) -> Dict[str, Any]:
    answers = [a for a in dict.fromkeys(a.strip() for a in answers if a and a.strip())]
    return {
        "id": str(id),
        "dataset": dataset,
        "lang": lang,
        "question": question.strip(),
        "answers": answers,
        "contexts": contexts,
        "supporting_facts": supporting_facts or [],
        "hops": hops,
        "type": type,
    }


def validate_sample(s: Dict[str, Any]) -> None:
    for k in REQUIRED_KEYS:
        if k not in s:
            raise ValueError(f"sample {s.get('id')} thiếu khoá '{k}'")
    if not s["answers"]:
        raise ValueError(f"sample {s['id']} không có đáp án")
    for c in s["contexts"]:
        if not isinstance(c.get("sentences"), list):
            raise ValueError(f"sample {s['id']}: contexts[].sentences phải là list")


def flatten_segments(sample: Dict[str, Any]) -> List[tuple]:
    """Trả về [(doc_idx, sent_idx, title, sentence), ...] theo thứ tự gốc."""
    out = []
    for di, c in enumerate(sample["contexts"]):
        for si, sent in enumerate(c["sentences"]):
            if sent and sent.strip():
                out.append((di, si, c["title"], sent.strip()))
    return out


def gold_sentence_keys(sample: Dict[str, Any]) -> set:
    """Tập (doc_idx, sent_idx) là bằng chứng vàng mức câu (nếu có)."""
    title_to_idx: Dict[str, List[int]] = {}
    for di, c in enumerate(sample["contexts"]):
        title_to_idx.setdefault(c["title"], []).append(di)
    keys = set()
    for title, sid in sample.get("supporting_facts", []):
        for di in title_to_idx.get(title, []):
            if 0 <= int(sid) < len(sample["contexts"][di]["sentences"]):
                keys.add((di, int(sid)))
    return keys


def gold_doc_indices(sample: Dict[str, Any]) -> set:
    """Tập doc_idx là đoạn hỗ trợ (mức đoạn)."""
    flagged = {i for i, c in enumerate(sample["contexts"]) if c.get("is_supporting")}
    if flagged:
        return flagged
    return {di for di, _ in gold_sentence_keys(sample)}
