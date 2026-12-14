"""Reader: nhận câu hỏi + ngữ cảnh (đã nén hoặc chưa) và sinh câu trả lời ngắn.

Owner: TV3. Mọi phương pháp dùng CHUNG một reader + một prompt để so sánh công bằng.
"""
from __future__ import annotations

import re

from .llm import LLMClient
from .utils import fill, load_text

_PREFIX = re.compile(r"^(final answer|answer|câu trả lời|trả lời|đáp án)\s*[:：]\s*", re.IGNORECASE)


def clean_answer(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    text = text.splitlines()[0].strip()
    text = _PREFIX.sub("", text)
    return text.strip().strip('"').strip("*").rstrip(".").strip()


class Reader:
    def __init__(self, llm: LLMClient, template_path: str, max_tokens: int = 32):
        self.llm = llm
        self.template = load_text(template_path)
        self.max_tokens = max_tokens

    def answer(self, question: str, context: str) -> str:
        prompt = fill(self.template, question=question, context=context)
        return clean_answer(self.llm.complete(prompt, max_tokens=self.max_tokens))
