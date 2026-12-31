"""Chấm điểm câu-bằng-chứng theo truy vấn: điểm ngữ nghĩa (dense) + điểm từ vựng (lexical).

Owner: TV1.

IterCOMP dùng S_dual = λ·S_sem + (1−λ)·S_lex với bge-m3:
  S_sem = tích vô hướng vector dense; S_lex = điểm khớp trọng số token (sparse) của bge-m3.
Bài báo không nói cách đưa hai điểm về cùng thang -> nhóm chuẩn hoá min-max trong từng mẫu
trước khi cộng (ghi trong docs/decisions.md, D4).

TfidfScorer là bản thay thế chạy CPU, không cần tải model — chỉ dùng để test / debug.
"""
from __future__ import annotations

import math
import threading
from collections import Counter, OrderedDict
from typing import Dict, List, Optional, Tuple

from ..utils import minmax, simple_tokenize


class Scorer:
    def scores(self, query: str, segments: List[str], cache_key: Optional[str] = None) -> Tuple[List[float], List[float]]:
        raise NotImplementedError


class BGEM3Scorer(Scorer):
    def __init__(self, model: str = "BAAI/bge-m3", use_fp16: bool = True, batch_size: int = 32, max_length: int = 512):
        try:
            from FlagEmbedding import BGEM3FlagModel
        except ImportError as e:  # pragma: no cover
            raise ImportError("Cần `pip install FlagEmbedding` để dùng bge-m3") from e
        self.model = BGEM3FlagModel(model, use_fp16=use_fp16)
        self.batch_size = batch_size
        self.max_length = max_length
        # cache_key -> (dense, lexical) của các câu trong 1 mẫu; giữ tối đa 64 mẫu gần nhất (đủ cho --workers <= 32)
        self._cache: "OrderedDict[str, tuple]" = OrderedDict()
        self._lock = threading.Lock()  # model trên GPU không an toàn khi nhiều luồng gọi cùng lúc

    def _encode(self, texts: List[str]):
        with self._lock:
            out = self.model.encode(
                texts,
                batch_size=self.batch_size,
                max_length=self.max_length,
                return_dense=True,
                return_sparse=True,
                return_colbert_vecs=False,
            )
        return out["dense_vecs"], out["lexical_weights"]

    def scores(self, query, segments, cache_key=None):
        hit = self._cache.get(cache_key) if cache_key is not None else None
        if hit is not None:
            s_dense, s_lex = hit
        else:
            s_dense, s_lex = self._encode(segments)
            if cache_key is not None:
                with self._lock:
                    self._cache[cache_key] = (s_dense, s_lex)
                    while len(self._cache) > 64:
                        self._cache.popitem(last=False)
        q_dense, q_lex = self._encode([query])
        sem = (s_dense @ q_dense[0]).tolist()
        lex = [float(self.model.compute_lexical_matching_score(q_lex[0], lw)) for lw in s_lex]
        return sem, lex


_STOP = set(
    "a an the of in on at to for from by with and or is are was were be been who what which when where whose "
    "how did does do that this as it its his her their than into about after before".split()
)


class TfidfScorer(Scorer):
    """Bản CPU thuần Python: cosine TF-IDF (thay S_sem) + overlap có trọng số IDF (thay S_lex)."""

    def scores(self, query, segments, cache_key=None):
        docs = [[t for t in simple_tokenize(s) if t.isalnum() and t not in _STOP] for s in segments]
        q = [t for t in simple_tokenize(query) if t.isalnum() and t not in _STOP]
        n = len(docs)
        df = Counter(t for d in docs for t in set(d))
        idf = {t: math.log((1 + n) / (1 + df.get(t, 0))) + 1.0 for t in set(df) | set(q)}

        def vec(tokens):
            tf = Counter(tokens)
            return {t: c * idf[t] for t, c in tf.items()}

        qv = vec(q)
        qn = math.sqrt(sum(v * v for v in qv.values())) or 1.0
        q_idf_sum = sum(idf[t] for t in set(q)) or 1.0
        sem, lex = [], []
        for d in docs:
            dv = vec(d)
            dn = math.sqrt(sum(v * v for v in dv.values())) or 1.0
            sem.append(sum(qv[t] * dv.get(t, 0.0) for t in qv) / (qn * dn))
            lex.append(sum(idf[t] for t in set(q) & set(d)) / q_idf_sum)
        return sem, lex


def dual_scores(scorer: Scorer, query: str, segments: List[str], lam: float, cache_key: Optional[str] = None,
                normalize: bool = True) -> List[float]:
    """S = λ·S_sem + (1−λ)·S_lex. normalize=False: cộng thẳng hai điểm gốc, đúng công thức viết trong bài báo (D27)."""
    sem, lex = scorer.scores(query, segments, cache_key=cache_key)
    if normalize:
        sem, lex = minmax(sem), minmax(lex)
    return [lam * s + (1 - lam) * l for s, l in zip(sem, lex)]


def build_scorer(cfg: Optional[dict]) -> Scorer:
    cfg = dict(cfg or {})
    kind = cfg.pop("type", "bge-m3")
    if kind in ("bge-m3", "bgem3"):
        return BGEM3Scorer(**cfg)
    if kind == "tfidf":
        return TfidfScorer()
    raise ValueError(f"scorer.type không hỗ trợ: {kind}")
