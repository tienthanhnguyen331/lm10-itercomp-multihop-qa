"""Baseline không cần thư viện ngoài: Raw, Oracle, Single-pass.

Owner: TV3.

- Raw        : giữ toàn bộ tài liệu (Ratio = 1) — cận dưới về nén.
- Oracle     : chỉ giữ các đoạn vàng (is_supporting) — cận trên về chất lượng ngữ cảnh.
- SinglePass : lọc bằng điểm kép đúng 1 lần theo câu hỏi gốc, không lặp, không gọi LLM.
               Đây cũng chính là ablation "w/o iterative refinement" của IterCOMP.
"""
from __future__ import annotations

from typing import List, Set

from ..data.schema import flatten_segments, gold_doc_indices
from ..utils import percentile
from .base import CompressionResult, Compressor, render_context
from .scorer import Scorer, dual_scores


class RawCompressor(Compressor):
    name = "raw"

    def compress(self, sample):
        kept = [(d, s) for d, s, _, _ in flatten_segments(sample)]
        return CompressionResult(text=render_context(sample), kept=kept)


class OracleCompressor(Compressor):
    name = "oracle"

    def compress(self, sample):
        gold = gold_doc_indices(sample)
        kept = [(d, s) for d, s, _, _ in flatten_segments(sample) if d in gold]
        return CompressionResult(text=render_context(sample, kept), kept=kept, info={"n_gold_docs": len(gold)})


def segment_texts(segs, with_title: bool) -> List[str]:
    return [f"{title}: {sent}" if with_title else sent for _, _, title, sent in segs]


def expand(selected: Set[int], segs, k: int) -> Set[int]:
    """Thêm k câu lân cận (cùng tài liệu) quanh mỗi câu được chọn — dùng cho IterCOMP+."""
    if k <= 0:
        return set(selected)
    pos = {(d, s): i for i, (d, s, _, _) in enumerate(segs)}
    out = set(selected)
    for i in selected:
        d, s = segs[i][0], segs[i][1]
        for off in range(-k, k + 1):
            j = pos.get((d, s + off))
            if j is not None:
                out.add(j)
    return out


def cache_key(sample: dict, with_title: bool) -> str:
    """Khoá cache của scorer: cùng một mẫu nhưng có / không ghép tiêu đề là hai bộ văn bản khác nhau."""
    return f"{sample['id']}|{'title' if with_title else 'plain'}"


def select_by_percentile(scores: List[float], q: float, inclusive: bool = False) -> Set[int]:
    """Câu có điểm > phân vị q (D6). inclusive=True: lấy >= như bất đẳng thức trong bài báo (D27)."""
    thr = percentile(scores, q)
    chosen = {i for i, v in enumerate(scores) if (v >= thr if inclusive else v > thr)}
    if not chosen:  # nhiều điểm bằng nhau -> lấy >=
        chosen = {i for i, v in enumerate(scores) if v >= thr}
    return chosen


class SinglePassCompressor(Compressor):
    name = "single_pass"

    def __init__(self, scorer: Scorer, lam: float = 0.6, percentile: float = 90, expand_neighbors: int = 0,
                 score_with_title: bool = True, normalize: bool = True, inclusive: bool = False):
        self.scorer, self.lam, self.q = scorer, lam, percentile
        self.expand_neighbors, self.score_with_title = expand_neighbors, score_with_title
        self.normalize, self.inclusive = normalize, inclusive

    def compress(self, sample):
        segs = flatten_segments(sample)
        texts = segment_texts(segs, self.score_with_title)
        scores = dual_scores(self.scorer, sample["question"], texts, self.lam,
                             cache_key=cache_key(sample, self.score_with_title), normalize=self.normalize)
        chosen = expand(select_by_percentile(scores, self.q, self.inclusive), segs, self.expand_neighbors)
        kept = sorted((segs[i][0], segs[i][1]) for i in chosen)
        return CompressionResult(text=render_context(sample, kept), kept=kept, info={"iterations": 1})
