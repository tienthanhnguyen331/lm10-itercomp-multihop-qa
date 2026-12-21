"""Chạy toàn bộ pipeline trên 3 mẫu tự tạo với LLM giả + scorer TF-IDF (không cần GPU / mạng)."""
import json
import re

import pytest

from lm10.compressors.itercomp import parse_judge
from lm10.llm import MockLLM
from lm10.compressors.scorer import TfidfScorer
from lm10.pipeline import Runner, load_config
from lm10.utils import read_jsonl

# (mẩu câu hỏi, bằng chứng cần thấy, đáp án, câu hỏi phụ nếu chưa đủ)
RULES = [
    ("Silver Harbor", "Zagreb", "Croatia", "Where was Anna Kovac born?"),
    ("Blue Fork or the Red Fork", "158 kilometres", "Blue Fork", "How long is the Red Fork?"),
    ("Orbit X1", "Hart Institute of Technology", "Hart Institute of Technology", None),
]
FOLLOW_3HOP = [("Lena Hart", "What did Lena Hart found?"), ("Nimbus Labs", "Who founded Nimbus Labs?")]


def responder(prompt: str) -> str:
    if "follow_up_question" in prompt:  # judge
        q = re.search(r"Question: (.*)", prompt).group(1)
        evidence = re.split(r"(?:Evidence|Information):", prompt, maxsplit=1)[1]  # prompt cũ | prompt theo bài báo (D15)
        for key, need, ans, follow in RULES:
            if key in q:
                if need in evidence:
                    return json.dumps({"answer": ans, "follow_up_question": ""})
                if follow is None:
                    follow = next((f for k, f in FOLLOW_3HOP if k in evidence), "Who makes the Orbit X1?")
                return "Sure! " + json.dumps({"answer": "unanswerable", "follow_up_question": follow})
        return '{"answer": "unanswerable", "follow_up_question": ""}'
    docs = prompt.split("Question:")[0]  # reader
    for _, _, ans, _ in RULES:
        if ans in docs:
            return f"Answer: {ans}."
    return "unknown"


@pytest.fixture
def cfg():
    return load_config("configs/default.yaml", ["scorer.type=tfidf"])


def run(cfg, method, tmp_path):
    r = Runner(cfg, method, "tiny", llm=MockLLM(responder), scorer=TfidfScorer())
    summary = r.run("tests/fixtures/tiny.jsonl", str(tmp_path / method), verbose=False)
    rows = {x["id"]: x for x in read_jsonl(str(tmp_path / method / "predictions.jsonl"))}
    return summary, rows


@pytest.mark.parametrize("method", ["raw", "oracle", "single_pass", "itercomp", "itercomp_plus", "itercomp_no_judge"])
def test_methods_run(cfg, tmp_path, method):
    summary, rows = run(cfg, method, tmp_path)
    assert summary["n"] == 3 and len(rows) == 3
    for r in rows.values():
        assert 0 < r["ratio"] <= 1.0
        assert r["n_llm_calls"] >= 1


def test_raw_and_oracle(cfg, tmp_path):
    s_raw, _ = run(cfg, "raw", tmp_path)
    s_orc, rows = run(cfg, "oracle", tmp_path)
    assert s_raw["Ratio"] == 1.0 and s_orc["Ratio"] < 1.0
    assert all(r["evidence_recall"] == 1.0 for r in rows.values())


def test_itercomp_iterates_and_compresses(cfg, tmp_path):
    summary, rows = run(cfg, "itercomp", tmp_path)
    bridge = rows["tiny-bridge-1"]
    assert bridge["iterations"] >= 2, bridge["trace"]
    assert bridge["stop_reason"] == "answerable"
    assert bridge["f1"] == 1.0 and bridge["ratio"] < 0.6
    assert summary["Ratio"] < 1.0


def test_resume_skips_done(cfg, tmp_path):
    run(cfg, "single_pass", tmp_path)
    llm = MockLLM(responder)
    r = Runner(cfg, "single_pass", "tiny", llm=llm, scorer=TfidfScorer())
    r.run("tests/fixtures/tiny.jsonl", str(tmp_path / "single_pass"), verbose=False)
    assert llm.n_calls == 0  # mọi mẫu đã có -> không gọi lại


def test_vietnamese_path(cfg, tmp_path):
    def vi_responder(prompt):
        if "follow_up_question" in prompt:
            ev = re.split(r"(?:Bằng chứng|Thông tin):", prompt, maxsplit=1)[1]
            if "Nghệ An" in ev:
                return '{"answer": "Nghệ An", "follow_up_question": ""}'
            return '{"answer": "unanswerable", "follow_up_question": "Trần Minh Khoa sinh ra ở đâu?"}'
        return "Nghệ An" if "Nghệ An" in prompt.split("Câu hỏi:")[0] else "không biết"

    r = Runner(cfg, "itercomp", "tiny_vi", llm=MockLLM(vi_responder), scorer=TfidfScorer(), lang="vi")
    s = r.run("tests/fixtures/tiny_vi.jsonl", str(tmp_path / "vi"), verbose=False)
    assert s["n"] == 1 and s["F1"] == 100.0


def test_parse_judge_variants():
    assert parse_judge('```json\n{"answer": "X", "follow_up_question": ""}\n```') == ("X", "", True)
    assert parse_judge('{"answer": "unanswerable", "follow_up_question": "Who?",}')[1] == "Who?"
    assert parse_judge("I think the answer is X")[2] is False


def test_itercomp_no_judge_uses_followup_prompt_and_runs_to_max_iter(cfg, tmp_path):
    seen_prompts = []
    followups = [
        "Who directed Silver Harbor?",
        "Where was Anna Kovac born?",
        "What country is Zagreb in?",
        "What year was Silver Harbor released?",
    ]
    call_idx = {"n": 0}

    def no_judge_responder(prompt: str) -> str:
        if "follow_up_question" in prompt:
            seen_prompts.append(prompt)
            i = call_idx["n"]
            call_idx["n"] += 1
            return json.dumps({"follow_up_question": followups[i % len(followups)]})
        return "Answer: Croatia."

    cfg_local = load_config("configs/default.yaml", ["scorer.type=tfidf", "methods.itercomp_no_judge.max_iter=4"])
    r = Runner(cfg_local, "itercomp_no_judge", "tiny", llm=MockLLM(no_judge_responder), scorer=TfidfScorer())
    assert "Previous follow-up questions:" in r.compressor.template
    r.run("tests/fixtures/tiny.jsonl", str(tmp_path / "no_judge"), limit=1, verbose=False)
    rows = read_jsonl(str(tmp_path / "no_judge" / "predictions.jsonl"))
    row = rows[0]

    assert row["iterations"] == 4
    assert row["stop_reason"] == "max_iter"
    assert row["judge_answer"] is None
    # max_iter=4 -> 3 lời gọi sinh câu hỏi phụ (không gọi ở vòng cuối) + 1 lời gọi reader = 4
    assert row["n_llm_calls"] == 4
    assert len(seen_prompts) == 3
    assert "(none)" in seen_prompts[0]
    assert followups[0] in seen_prompts[1]
    assert followups[1] in seen_prompts[2]

    # kiểm tra bản tiếng Việt chọn đúng prompt followup_only_vi
    r_vi = Runner(cfg_local, "itercomp_no_judge", "tiny_vi", llm=MockLLM(no_judge_responder), scorer=TfidfScorer(), lang="vi")
    assert "Các câu hỏi phụ đã hỏi trước đó:" in r_vi.compressor.template
