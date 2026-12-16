"""Baseline Selective-Context (Li et al., 2023): bỏ các cụm từ có self-information thấp theo GPT-2.

Owner: TV3.   Cài trên Kaggle (thư viện ghim spacy==3.2.0 quá cũ nên cài --no-deps):
    pip install -q selective-context --no-deps
    pip install -q spacy nltk
    python -m spacy download en_core_web_sm

- Nén từng tài liệu riêng để giữ dòng "Title: ..." (thư viện gộp mọi khoảng trắng làm một).
- reduce_ratio = tỉ lệ cụm từ BỊ BỎ (ngược với `rate` của LLMLingua là tỉ lệ GIỮ).
  Chỉnh sao cho cột Ratio gần Ratio của IterCOMP trên cùng dataset.
- Chỉ hỗ trợ tiếng Anh (GPT-2 + spaCy en_core_web_sm).
"""
from __future__ import annotations

from .base import CompressionResult, Compressor


class SelectiveContextCompressor(Compressor):
    name = "selective_context"

    def __init__(self, reduce_ratio: float = 0.5, reduce_level: str = "phrase", model_type: str = "gpt2"):
        from selective_context import SelectiveContext

        self.sc = SelectiveContext(model_type=model_type, lang="en")
        self.reduce_ratio = reduce_ratio
        self.reduce_level = reduce_level

    def compress(self, sample):
        blocks = []
        for c in sample["contexts"]:
            body = " ".join(s.strip() for s in c["sentences"] if s and s.strip())
            if not body:
                continue
            kept_text, _removed = self.sc(body, reduce_ratio=self.reduce_ratio, reduce_level=self.reduce_level)
            kept_text = " ".join(kept_text.split())
            if kept_text:
                blocks.append(f"Title: {c['title']}\n{kept_text}")
        return CompressionResult(text="\n\n".join(blocks), kept=None,
                                 info={"reduce_ratio": self.reduce_ratio, "reduce_level": self.reduce_level})
