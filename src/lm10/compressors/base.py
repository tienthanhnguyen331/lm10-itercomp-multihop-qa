"""Giao diện chung cho mọi phương pháp nén.

Owner: TV1 (giao diện) — mọi compressor mới phải kế thừa Compressor và trả CompressionResult.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple


@dataclass
class CompressionResult:
    text: str  # prompt ngữ cảnh đã nén, đưa thẳng vào reader
    kept: Optional[List[Tuple[int, int]]] = None  # (doc_idx, sent_idx) giữ lại; None với nén mức token
    n_llm_calls: int = 0  # lời gọi LLM do bước nén gây ra (không tính reader)
    info: Dict[str, Any] = field(default_factory=dict)  # vết chạy: số vòng, câu hỏi phụ, ...


class Compressor:
    name = "base"

    def compress(self, sample: dict) -> CompressionResult:  # pragma: no cover
        raise NotImplementedError


def render_context(sample: dict, kept: Optional[Iterable[Tuple[int, int]]] = None) -> str:
    """Ghép ngữ cảnh theo thứ tự gốc, nhóm theo tài liệu.

    kept=None -> toàn bộ tài liệu (Raw). Format giống nhau cho mọi phương pháp để Ratio công bằng.
    """
    keep = None if kept is None else {tuple(k) for k in kept}
    blocks = []
    for di, c in enumerate(sample["contexts"]):
        sents = [s for si, s in enumerate(c["sentences"]) if s and (keep is None or (di, si) in keep)]
        if sents:
            blocks.append(f"Title: {c['title']}\n" + " ".join(s.strip() for s in sents))
    return "\n\n".join(blocks)
