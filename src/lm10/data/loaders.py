"""Chuyển file gốc của từng dataset sang schema thống nhất (xem schema.py).

Owner: TV2.

File gốc cần tải (xem data/README.md):
- HotpotQA  : hotpot_dev_distractor_v1.json        (list JSON, 10 đoạn / câu hỏi)
- 2Wiki     : dev.json của 2WikiMultihopQA         (list JSON, 10 đoạn / câu hỏi)
- MuSiQue   : musique_ans_v1.0_dev.jsonl           (JSONL, 20 đoạn / câu hỏi, chỉ answerable)
- ViMQA     : Hugging Face nguyenlab/vimqa         (định dạng giống HotpotQA, tải bằng prepare_data.py --hf)
"""
from __future__ import annotations

import json
import random
from typing import Callable, Dict, List

from ..utils import nfc, split_sentences
from .schema import make_sample, validate_sample


def _read_any(path: str) -> List[dict]:
    """Đọc .json (list) hoặc .jsonl."""
    with open(path, encoding="utf-8") as f:
        head = f.read(1)
        f.seek(0)
        if head == "[":
            return json.load(f)
        return [json.loads(line) for line in f if line.strip()]


def _pairs(field, key_a: str, key_b: str) -> list:
    """Chuẩn hoá 2 kiểu lưu của HotpotQA-like:
    - bản gốc (file JSON): [[a, b], ...]
    - bản Hugging Face (parquet / to_json): {key_a: [a, ...], key_b: [b, ...]}
    """
    if isinstance(field, dict):
        return list(zip(field.get(key_a, []), field.get(key_b, [])))
    return [tuple(x) for x in (field or [])]


def _hotpot_like(path: str, dataset: str, lang: str) -> List[dict]:
    """HotpotQA, 2Wiki và ViMQA cùng dạng: context = [[title, [sent, ...]], ...]
    (hoặc dạng cột của Hugging Face: context = {"title": [...], "sentences": [[...]]})."""
    out = []
    for ex in _read_any(path):
        if not ex.get("answer"):  # tập test không có đáp án -> bỏ
            continue
        sf = [[nfc(t), int(i)] for t, i in _pairs(ex.get("supporting_facts"), "title", "sent_id")]
        sf_titles = {t for t, _ in sf}
        contexts = []
        for title, sents in _pairs(ex["context"], "title", "sentences"):
            title = nfc(title)
            contexts.append(
                {
                    "title": title,
                    "sentences": [nfc(s).strip() for s in sents],
                    "is_supporting": title in sf_titles,
                }
            )
        if dataset in ("2wiki", "vimqa"):
            # 2Wiki: 2 với comparison/inference/compositional, 4 với bridge_comparison.
            # ViMQA: khoảng 1/3 số câu chỉ cần MỘT đoạn văn, không phải câu nào cũng nhiều bước (D27).
            hops = len(sf_titles) or None
        else:
            hops = 2
        out.append(
            make_sample(
                id=ex.get("_id") or ex.get("id"),
                dataset=dataset,
                lang=lang,
                question=nfc(ex["question"]),
                answers=[nfc(ex["answer"])] + [nfc(a) for a in ex.get("answer_aliases", [])],
                contexts=contexts,
                supporting_facts=sf,
                hops=hops,
                type=ex.get("type"),
            )
        )
    return out


def load_hotpotqa(path: str) -> List[dict]:
    return _hotpot_like(path, "hotpotqa", "en")


def load_2wiki(path: str) -> List[dict]:
    return _hotpot_like(path, "2wiki", "en")


def load_vimqa(path: str) -> List[dict]:
    return _hotpot_like(path, "vimqa", "vi")


def load_musique(path: str) -> List[dict]:
    out = []
    for ex in _read_any(path):
        if ex.get("answerable") is False:
            continue
        contexts = []
        for p in ex["paragraphs"]:
            contexts.append(
                {
                    "title": nfc(p["title"]),
                    "sentences": split_sentences(p["paragraph_text"], "en"),
                    "is_supporting": bool(p.get("is_supporting")),
                }
            )
        hops = len(ex.get("question_decomposition", [])) or None
        if hops is None and str(ex["id"])[:1].isdigit():  # id dạng "3hop1__..."
            hops = int(str(ex["id"])[0])
        out.append(
            make_sample(
                id=ex["id"],
                dataset="musique",
                lang="en",
                question=nfc(ex["question"]),
                answers=[nfc(ex["answer"])] + [nfc(a) for a in ex.get("answer_aliases", [])],
                contexts=contexts,
                supporting_facts=[],  # MuSiQue chỉ đánh dấu mức đoạn (is_supporting)
                hops=hops,
                type=str(ex["id"]).split("__")[0] if "__" in str(ex["id"]) else None,
            )
        )
    return out


LOADERS: Dict[str, Callable[[str], List[dict]]] = {
    "hotpotqa": load_hotpotqa,
    "2wiki": load_2wiki,
    "musique": load_musique,
    "vimqa": load_vimqa,
}


def load_dataset(name: str, path: str) -> List[dict]:
    if name not in LOADERS:
        raise KeyError(f"Dataset '{name}' chưa có loader. Có: {list(LOADERS)}")
    samples = LOADERS[name](path)
    for s in samples:
        validate_sample(s)
    return samples


def sample_subset(samples: List[dict], n: int, seed: int = 42) -> List[dict]:
    """Lấy n mẫu ngẫu nhiên cố định theo seed; giữ thứ tự gốc để dễ đối chiếu."""
    if n <= 0 or n >= len(samples):
        return list(samples)
    rng = random.Random(seed)
    idx = sorted(rng.sample(range(len(samples)), n))
    return [samples[i] for i in idx]
