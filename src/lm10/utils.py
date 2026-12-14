"""Tiện ích dùng chung: đọc/ghi JSONL, đếm token, tách câu, phân vị.

Owner: TV1 (tích hợp). Ai sửa file này phải báo cả nhóm vì mọi module đều dùng.
"""
from __future__ import annotations

import json
import os
import random
import re
import unicodedata
from typing import Iterable, Iterator, List, Optional


# ----------------------------------------------------------------------------
# JSONL
# ----------------------------------------------------------------------------
def read_jsonl(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def iter_jsonl(path: str) -> Iterator[dict]:
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def write_jsonl(path: str, rows: Iterable[dict]) -> int:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    n = 0
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def append_jsonl(path: str, row: dict) -> None:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def set_seed(seed: int) -> None:
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except ImportError:  # pragma: no cover
        pass


# ----------------------------------------------------------------------------
# Văn bản
# ----------------------------------------------------------------------------
def nfc(text: str) -> str:
    """Chuẩn hoá Unicode NFC — bắt buộc với tiếng Việt (dấu tổ hợp vs dựng sẵn)."""
    return unicodedata.normalize("NFC", text)


_SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+(?=[\"'“(\[]?[A-ZÀ-Ỹ0-9])")


def split_sentences(text: str, lang: str = "en") -> List[str]:
    """Tách câu đơn giản bằng regex; tiếng Việt dùng underthesea nếu đã cài.

    HotpotQA / 2Wiki / ViMQA đã tách câu sẵn, chỉ MuSiQue (đoạn văn) cần hàm này.
    """
    text = nfc(text).strip()
    if not text:
        return []
    if lang == "vi":
        try:  # tuỳ chọn: pip install underthesea
            from underthesea import sent_tokenize  # type: ignore

            return [s.strip() for s in sent_tokenize(text) if s.strip()]
        except ImportError:
            pass
    return [s.strip() for s in _SENT_SPLIT.split(text) if s.strip()]


_WORD = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def simple_tokenize(text: str) -> List[str]:
    return _WORD.findall(nfc(text).lower())


class TokenCounter:
    """Đếm token để tính Ratio.

    - name=None  -> đếm xấp xỉ bằng regex (từ + dấu câu), không cần tải gì.
    - name=<HF tokenizer> -> dùng tokenizer của reader (khuyến nghị cho bảng cuối,
      ví dụ "Qwen/Qwen2.5-7B-Instruct"; Llama cần đăng nhập HF vì là gated model).
    """

    def __init__(self, name: Optional[str] = None):
        self.name = name or "regex"
        self._tok = None
        if name:
            from transformers import AutoTokenizer  # lazy

            self._tok = AutoTokenizer.from_pretrained(name)

    def __call__(self, text: str) -> int:
        if not text:
            return 0
        if self._tok is None:
            return len(simple_tokenize(text))
        return len(self._tok.encode(text, add_special_tokens=False))


def percentile(values: List[float], q: float) -> float:
    """Phân vị q (0..100), nội suy tuyến tính như numpy.percentile mặc định."""
    if not values:
        raise ValueError("empty values")
    xs = sorted(values)
    if len(xs) == 1:
        return xs[0]
    pos = (len(xs) - 1) * q / 100.0
    lo = int(pos)
    hi = min(lo + 1, len(xs) - 1)
    frac = pos - lo
    return xs[lo] + (xs[hi] - xs[lo]) * frac


def minmax(values: List[float]) -> List[float]:
    if not values:
        return []
    lo, hi = min(values), max(values)
    if hi - lo < 1e-12:
        return [0.0 for _ in values]
    return [(v - lo) / (hi - lo) for v in values]


def load_text(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def fill(template: str, **kwargs: str) -> str:
    """Điền {key} bằng replace (không dùng str.format để JSON trong prompt khỏi phải escape)."""
    out = template
    for k, v in kwargs.items():
        out = out.replace("{" + k + "}", v)
    return out
