"""Registry: tên phương pháp trong config -> lớp compressor.

Thêm phương pháp mới: viết lớp kế thừa Compressor, rồi thêm 1 nhánh vào build_compressor.
`method` có thể là tên gốc ("itercomp") hoặc biến thể khai báo trong config với khoá `base`
(ví dụ itercomp_plus: {base: itercomp, expand_neighbors: 1, query_mode: concat}).
"""
from __future__ import annotations

from typing import Optional

from ..llm import LLMClient
from .base import CompressionResult, Compressor, render_context  # noqa: F401
from .baselines import OracleCompressor, RawCompressor, SinglePassCompressor
from .itercomp import IterCOMP
from .scorer import Scorer

BASE_METHODS = ("raw", "oracle", "single_pass", "itercomp", "llmlingua2", "longllmlingua", "selective_context")


def build_compressor(base: str, params: dict, *, llm: Optional[LLMClient] = None, scorer: Optional[Scorer] = None,
                     judge_prompt: Optional[str] = None) -> Compressor:
    params = dict(params or {})
    if base == "raw":
        return RawCompressor()
    if base == "oracle":
        return OracleCompressor()
    if base == "single_pass":
        assert scorer is not None, "single_pass cần scorer"
        return SinglePassCompressor(scorer, **params)
    if base == "itercomp":
        assert llm is not None and scorer is not None and judge_prompt, "itercomp cần llm, scorer, judge_prompt"
        return IterCOMP(llm, scorer, judge_prompt, **params)
    if base == "llmlingua2":
        from .llmlingua_wrappers import LLMLingua2Compressor

        return LLMLingua2Compressor(**params)
    if base == "longllmlingua":
        from .llmlingua_wrappers import LongLLMLinguaCompressor

        return LongLLMLinguaCompressor(**params)
    if base == "selective_context":
        from .selective_context import SelectiveContextCompressor

        return SelectiveContextCompressor(**params)
    raise KeyError(f"Phương pháp '{base}' chưa có. Có: {BASE_METHODS}")
