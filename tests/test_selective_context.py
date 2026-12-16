"""Test baseline Selective-Context bằng một thư viện giả (không cần GPU, torch hay spaCy).  Owner: TV3."""
import sys
import types

from lm10.compressors import build_compressor
from lm10.pipeline import NOT_THREAD_SAFE
from lm10.utils import read_jsonl


class FakeSC:
    """Giả lập SelectiveContext: bỏ nửa sau số từ của mỗi tài liệu."""

    def __init__(self, model_type="gpt2", lang="en"):
        assert lang == "en"

    def __call__(self, text, reduce_ratio=0.35, reduce_level="phrase"):
        words = text.split()
        keep = max(1, int(len(words) * (1 - reduce_ratio)))
        return " ".join(words[:keep]), words[keep:]


def test_selective_context_wrapper(monkeypatch):
    monkeypatch.setitem(sys.modules, "selective_context", types.SimpleNamespace(SelectiveContext=FakeSC))
    comp = build_compressor("selective_context", {"reduce_ratio": 0.5})
    sample = read_jsonl("tests/fixtures/tiny.jsonl")[0]
    res = comp.compress(sample)
    assert res.kept is None                       # nén mức cụm từ -> không có danh sách câu
    assert res.text.count("Title: ") == len(sample["contexts"])
    assert len(res.text.split()) < sum(len(" ".join(c["sentences"]).split()) for c in sample["contexts"])
    assert "selective_context" in NOT_THREAD_SAFE  # GPT-2 dùng chung -> nén tuần tự
