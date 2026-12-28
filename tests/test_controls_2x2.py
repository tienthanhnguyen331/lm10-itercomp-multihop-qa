"""Đối chứng 2x2: {dừng theo judge} x {LLM được xem câu hỏi phụ đã hỏi} (configs/default.yaml, 26/12)."""
import json

import pytest

from lm10.compressors.scorer import TfidfScorer
from lm10.llm import MockLLM
from lm10.pipeline import Runner, load_config
from test_itercomp_v2 import FOLLOWUPS, synthetic_sample

# phương pháp: (dừng theo judge?, được xem câu hỏi cũ?)
CELLS = {
    "itercomp": (True, False),
    "itercomp_history": (True, True),
    "itercomp_no_judge_nohistory": (False, False),
    "itercomp_no_judge": (False, True),
}


def compress(method, accept_at=3, follow=FOLLOWUPS):
    """Judge giả: chưa đủ ở các vòng đầu, nói đủ từ vòng accept_at (vẫn kèm câu hỏi phụ mới)."""
    prompts = []

    def responder(prompt):
        prompts.append(prompt)
        n = len(prompts)
        return json.dumps({"answer": "answerable" if n >= accept_at else "unanswerable", "follow_up_question": follow[n - 1]})

    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, method, "tiny", llm=MockLLM(responder), scorer=TfidfScorer())
    return r.compressor.compress(synthetic_sample()), prompts, r


@pytest.mark.parametrize("method", CELLS)
def test_each_cell_has_the_right_stop_and_history(method):
    stops, history = CELLS[method]
    res, prompts, _ = compress(method)
    assert (res.info["stop_reason"], res.info["iterations"]) == (("answerable", 3) if stops else ("max_iter", 5))
    assert len(prompts) == (3 if stops else 4)
    for i, p in enumerate(prompts):
        assert "{" + "previous_questions}" not in p and "{" + "evidence}" not in p
        assert ("Previous follow-up questions:" in p) == history
        assert [q in p for q in FOLLOWUPS[:i]] == [history] * i


@pytest.mark.parametrize("method", CELLS)
def test_a_repeated_question_ends_every_cell(method):
    res, prompts, _ = compress(method, accept_at=99, follow=[FOLLOWUPS[0], FOLLOWUPS[0].upper()])
    assert res.info["stop_reason"] == "repeated_query" and len(prompts) == 2


def test_history_cells_differ_from_their_pair_only_by_the_history_lines():
    read = lambda name: open(f"prompts/{name}.txt", encoding="utf-8").read().splitlines()
    pairs = [("answerability_en_paper", "answerability_en_paper_history"), ("followup_only_en_nohistory", "followup_only_en")]
    for without, with_history in pairs:
        extra = [line for line in read(with_history) if line not in read(without)]
        assert extra == ["Previous follow-up questions:", "{previous_questions}",
                         "- Do not repeat the Question or any Previous follow-up questions; ask about a different entity, step, or supporting detail."]


def test_new_cells_share_every_other_setting_and_record_their_prompt():
    base = {k: v for k, v in compress("itercomp")[2].params.items() if k in ("lam", "percentile", "max_iter")}
    for method, prompt in (("itercomp_history", "answerability_en_paper_history"), ("itercomp_no_judge_nohistory", "followup_only_en_nohistory")):
        params = compress(method)[2].params
        assert {k: params[k] for k in base} == base and params["judge_prompt"] == f"prompts/{prompt}.txt"
        assert params["use_answerability"] is CELLS[method][0]
