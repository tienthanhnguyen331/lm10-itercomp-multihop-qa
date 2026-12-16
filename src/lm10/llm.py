"""Client LLM dùng chung cho reader và judge (answerability) — có cache đĩa.

Owner: TV3.

Hỗ trợ mọi endpoint tương thích OpenAI Chat Completions:
  - vLLM:   vllm serve <model>  ->  base_url = http://localhost:8000/v1
  - Ollama: base_url = http://localhost:11434/v1
  - API trả phí / miễn phí có endpoint OpenAI-compatible (đặt API key qua biến môi trường)
Cache SQLite giúp chạy lại không tốn thêm lời gọi (resume, đổi metric, v.v.).
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import time
from typing import Callable, Dict, List, Optional

Messages = List[Dict[str, str]]


class LLMClient:
    """Giao diện chung. Lớp con cài _call()."""

    def __init__(self, model: str, temperature: float = 0.0, max_tokens: int = 64, cache_path: Optional[str] = None):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.n_calls = 0  # số lời gọi thật (không tính cache hit)
        self.n_requests = 0  # số lần chat() được gọi (tính cả cache hit) -> dùng cho bảng chi phí
        self._lock = threading.Lock()  # chat() được gọi từ nhiều luồng khi chạy --workers > 1
        self._db = None
        if cache_path:
            os.makedirs(os.path.dirname(cache_path) or ".", exist_ok=True)
            self._db = sqlite3.connect(cache_path, check_same_thread=False)
            self._db.execute("CREATE TABLE IF NOT EXISTS cache (k TEXT PRIMARY KEY, v TEXT)")

    def _key(self, messages: Messages, max_tokens: int) -> str:
        raw = json.dumps([self.model, messages, self.temperature, max_tokens], ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    def chat(self, messages: Messages, max_tokens: Optional[int] = None) -> str:
        max_tokens = max_tokens or self.max_tokens
        key = self._key(messages, max_tokens)
        with self._lock:
            self.n_requests += 1
            if self._db is not None:
                row = self._db.execute("SELECT v FROM cache WHERE k=?", (key,)).fetchone()
                if row:
                    return row[0]
        out = self._call(messages, max_tokens)  # gọi mạng ngoài lock để các luồng chạy song song
        with self._lock:
            self.n_calls += 1
            if self._db is not None and self.temperature == 0:
                self._db.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)", (key, out))
                self._db.commit()
        return out

    def complete(self, prompt: str, max_tokens: Optional[int] = None) -> str:
        return self.chat([{"role": "user", "content": prompt}], max_tokens)

    def _call(self, messages: Messages, max_tokens: int) -> str:  # pragma: no cover
        raise NotImplementedError


class OpenAICompatClient(LLMClient):
    def __init__(
        self,
        model: str,
        base_url: Optional[str] = None,
        api_key_env: str = "OPENAI_API_KEY",
        max_retries: int = 5,
        **kw,
    ):
        super().__init__(model, **kw)
        try:
            from openai import OpenAI
        except ImportError as e:  # pragma: no cover
            raise ImportError("Cần `pip install openai>=1.0`") from e
        api_key = os.environ.get(api_key_env) or "EMPTY"  # vLLM/Ollama không cần key thật
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.max_retries = max_retries

    def _call(self, messages: Messages, max_tokens: int) -> str:
        delay = 2.0
        for attempt in range(self.max_retries):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=max_tokens,
                )
                return (resp.choices[0].message.content or "").strip()
            except Exception as e:  # rate limit, mạng chập chờn...
                if attempt == self.max_retries - 1:
                    raise
                print(f"[llm] lỗi {type(e).__name__}: {e} -> thử lại sau {delay:.0f}s")
                time.sleep(delay)
                delay *= 2
        return ""


class MockLLM(LLMClient):
    """LLM giả cho unit test / chạy thử pipeline không cần GPU.

    responder(prompt_text) -> str. Mặc định: prompt judge -> JSON "unanswerable" không có câu hỏi phụ
    (IterCOMP dừng sau 1 vòng); prompt reader -> "unknown". Chỉ để kiểm tra luồng chạy, không có ý nghĩa điểm số.
    """

    def __init__(self, responder: Optional[Callable[[str], str]] = None, **kw):
        kw.setdefault("model", "mock")
        super().__init__(**kw)
        self.responder = responder or _default_mock

    def _call(self, messages: Messages, max_tokens: int) -> str:
        return self.responder(messages[-1]["content"])


def _default_mock(prompt: str) -> str:
    if "follow_up_question" in prompt:
        return '{"answer": "unanswerable", "missing_information": "", "follow_up_question": ""}'
    return "unknown"


def build_llm(cfg: Optional[dict]) -> Optional[LLMClient]:
    if not cfg:
        return None
    cfg = dict(cfg)
    kind = cfg.pop("type", "openai")
    if kind == "openai":
        return OpenAICompatClient(**cfg)
    if kind == "mock":
        # không dùng cache và đổi tên model để kết quả giả không bao giờ lẫn vào cache của model thật
        return MockLLM(model="mock", temperature=cfg.get("temperature", 0.0), max_tokens=cfg.get("max_tokens", 64))
    raise ValueError(f"llm.type không hỗ trợ: {kind}")
