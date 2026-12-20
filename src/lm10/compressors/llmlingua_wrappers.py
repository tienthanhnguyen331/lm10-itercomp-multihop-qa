"""Bọc thư viện microsoft/LLMLingua cho 2 baseline nén mức token.

Owner: TV3.   pip install llmlingua

- LLMLingua-2  : phân loại token giữ/bỏ bằng XLM-RoBERTa (đa ngữ -> dùng được cho tiếng Việt).
- LongLLMLingua: perplexity có điều kiện theo câu hỏi bằng một LM nhỏ (mặc định Llama-2-7B,
                 tốn VRAM; trên T4 có thể đổi sang model nhỏ hơn và ghi vào docs/decisions.md).

Đặt `rate` (tỉ lệ giữ lại) gần Ratio trung bình của IterCOMP trên cùng dataset để so công bằng.
Các phương pháp này không trả danh sách câu giữ lại -> Evidence recall = None,
dùng Answer-in-context thay thế.
"""
from __future__ import annotations

from .base import CompressionResult, Compressor, render_context


def _contexts(sample):
    return [b for b in render_context(sample).split("\n\n") if b.strip()]


class LLMLingua2Compressor(Compressor):
    name = "llmlingua2"

    def __init__(self, model_name: str = "microsoft/llmlingua-2-xlm-roberta-large-meetingbank", rate: float = 0.2,
                 device_map: str = "cuda"):
        from llmlingua import PromptCompressor

        self.pc = PromptCompressor(model_name=model_name, use_llmlingua2=True, device_map=device_map)
        self.rate = rate

    def compress(self, sample):
        out = self.pc.compress_prompt(_contexts(sample), rate=self.rate, force_tokens=["\n", "?"])
        return CompressionResult(text=out["compressed_prompt"], kept=None, info={"rate": self.rate})


def _patch_legacy_kv(model):
    """Bọc model.forward để tương thích llmlingua 0.2.2 với transformers 5.x.

    llmlingua unpack `for k, v in past_key_values` (2 phần tử) và truyền list [[k, v], ...]
    ngược lại vào forward; còn transformers 5.x trả DynamicCache (yield 3 phần tử) và yêu cầu DynamicCache.
    """
    try:
        from transformers.cache_utils import DynamicCache
    except ImportError:
        return

    orig_forward = model.forward

    def _compat_forward(*args, **kwargs):
        pkv = kwargs.get("past_key_values")
        if isinstance(pkv, (list, tuple)) and pkv and not isinstance(pkv, DynamicCache):
            cache = DynamicCache()
            for idx, kv in enumerate(pkv):
                cache.update(kv[0], kv[1], idx)
            kwargs["past_key_values"] = cache
        out = orig_forward(*args, **kwargs)
        out_pkv = getattr(out, "past_key_values", None)
        if isinstance(out_pkv, DynamicCache) and hasattr(out_pkv, "layers"):
            out.past_key_values = [(layer.keys, layer.values) for layer in out_pkv.layers]
        return out

    model.forward = _compat_forward


class LongLLMLinguaCompressor(Compressor):
    name = "longllmlingua"

    def __init__(self, model_name: str = "NousResearch/Llama-2-7b-hf", rate: float = 0.2, device_map: str = "cuda"):
        from llmlingua import PromptCompressor

        self.pc = PromptCompressor(model_name=model_name, device_map=device_map)
        _patch_legacy_kv(self.pc.model)
        self.rate = rate

    def compress(self, sample):
        out = self.pc.compress_prompt(
            _contexts(sample),
            question=sample["question"],
            rate=self.rate,
            condition_in_question="after_condition",
            reorder_context="sort",
            dynamic_context_compression_ratio=0.3,
            condition_compare=True,
            context_budget="+100",
            rank_method="longllmlingua",
        )
        text = out["compressed_prompt"].rstrip()
        # compress_prompt nối câu hỏi vào cuối; reader đã tự thêm câu hỏi nên bỏ đi để không lặp
        if text.endswith(sample["question"]):
            text = text[: -len(sample["question"])].rstrip()
        return CompressionResult(text=text, kept=None, info={"rate": self.rate})
