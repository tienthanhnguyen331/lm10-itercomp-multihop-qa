"""IterCOMP+ v2 (D19): novelty, prompt judge có câu hỏi phụ đã hỏi + tiêu đề đoạn chưa lấy, judge_prompt theo phương pháp."""
import json
import sys

import pytest

from lm10.compressors.itercomp import IterCOMP, candidate_titles, top_unselected
from lm10.compressors.scorer import TfidfScorer
from lm10.data import flatten_segments
from lm10.data.schema import make_sample
from lm10.llm import MockLLM
from lm10.pipeline import Runner, load_config
from lm10.utils import read_jsonl
from test_pipeline_smoke import responder as smoke_responder

TITLES_PROMPT = "prompts/answerability_en_titles.txt"
V2_METHODS = ["plus_S", "plus_SJ", "plus_SJT", "plus_SJTV", "plus_SJTVN"]


def synthetic_sample():
    """8 đoạn x 5 câu; 4 câu nhắc "zeta" (nằm ở 3 đoạn), còn lại là câu nhiễu giống nhau."""
    docs = []
    for d in range(8):
        sents = [f"Doc{d} sentence {s} mentions topic{d}{s} and widget{d}." for s in range(5)]
        docs.append({"title": f"Doc{d}", "sentences": sents, "is_supporting": d < 2})
    docs[0]["sentences"][0] = "Zeta crystals were first described by Doc0 researchers."
    docs[0]["sentences"][1] = "The zeta process relies on rare zeta crystals."
    docs[3]["sentences"][2] = "A zeta lattice is unrelated to Doc3 widgets."
    docs[5]["sentences"][4] = "Zeta rays were measured at Doc5 station."
    return make_sample(id="syn-1", dataset="tiny", lang="en", question="What are zeta crystals?", answers=["x"],
                       contexts=docs, supporting_facts=[["Doc0", 0]], hops=2, type="bridge")


FOLLOWUPS = ["What is the zeta process?", "How are zeta rays measured?", "Where is the zeta lattice used?", "Who studied zeta?"]


def run_synthetic(novelty, prompt=TITLES_PROMPT, expand_neighbors=0, max_iter=4):
    follow, seen = iter(FOLLOWUPS), []

    def responder(prompt_text):
        if "follow_up_question" in prompt_text:
            seen.append(prompt_text)
            return json.dumps({"answer": "unanswerable", "follow_up_question": next(follow)})
        return "x"

    c = IterCOMP(MockLLM(responder), TfidfScorer(), prompt, novelty=novelty, expand_neighbors=expand_neighbors, max_iter=max_iter)
    return c.compress(synthetic_sample()), seen


def test_top_unselected_skips_selected_and_breaks_ties_by_index():
    scores = [0.9, 0.8, 0.8, 0.1, 0.8]
    assert top_unselected(scores, {0}, 2) == {1, 2}
    assert top_unselected(scores, set(), 3) == {0, 1, 2}
    assert top_unselected(scores, {0, 1, 2, 3, 4}, 2) == set()
    assert top_unselected(scores, set(), 0) == set()


def test_candidate_titles_lists_only_documents_without_selected_sentence():
    segs = flatten_segments(synthetic_sample())
    first = {i for i, (d, _, _, _) in enumerate(segs) if d in (0, 3)}
    lines = candidate_titles(segs, first).splitlines()
    assert lines == [f"- Doc{d}" for d in (1, 2, 4, 5, 6, 7)]
    assert candidate_titles(segs, set(range(len(segs)))) == "(none)"


def test_default_still_repeats_same_sentences_but_novelty_adds_new_ones():
    off, _ = run_synthetic(novelty=0.0)
    steps = [(t["n_picked"], t["n_new"]) for t in off.info["trace"]]
    assert steps[0][1] > 0 and all(new == 0 for _, new in steps[1:]), steps  # hành vi cũ: truy vấn gần giống -> không có câu mới

    full, _ = run_synthetic(novelty=1.0)
    m1 = full.info["trace"][0]["n_picked"]
    assert [t["n_new"] for t in full.info["trace"][1:]] == [m1] * 3
    assert full.info["trace"][-1]["n_selected"] == 4 * m1

    half, _ = run_synthetic(novelty=0.5)
    assert [t["n_new"] for t in half.info["trace"][1:]] == [-(-m1 // 2)] * 3  # ceil(0.5 * m1)


def test_novelty_first_round_is_unchanged():
    a, _ = run_synthetic(novelty=0.0)
    b, _ = run_synthetic(novelty=0.5)
    ta, tb = a.info["trace"][0], b.info["trace"][0]
    assert (ta["n_new"], ta["n_selected"], ta["n_picked"]) == (tb["n_new"], tb["n_selected"], tb["n_picked"])


def test_judge_prompt_shows_unretrieved_titles_and_previous_followups():
    _, prompts = run_synthetic(novelty=1.0)
    assert len(prompts) == 4

    def parts(p):
        ev = p.split("Evidence:\n", 1)[1].split("\n\nTitles of other documents", 1)[0]
        cand = p.split("not yet retrieved:\n", 1)[1].split("\n\nPrevious follow-up questions", 1)[0]
        prev = p.split("(already searched):\n", 1)[1].split("\n\nInstructions:", 1)[0]
        return ev, cand, prev

    ev, cand, prev = parts(prompts[0])
    shown = {line[len("Title: "):] for line in ev.splitlines() if line.startswith("Title: ")}
    listed = {line[2:] for line in cand.splitlines()}
    assert shown and listed and not (shown & listed) and shown | listed == {f"Doc{d}" for d in range(8)}
    assert prev == "(none)"

    ev2, cand2, prev2 = parts(prompts[1])
    assert prev2 == f"- {FOLLOWUPS[0]}"
    shown2 = {line[len("Title: "):] for line in ev2.splitlines() if line.startswith("Title: ")}
    assert shown <= shown2 and not (shown2 & {line[2:] for line in cand2.splitlines()})
    assert parts(prompts[3])[2] == "\n".join(f"- {q}" for q in FOLLOWUPS[:3])


def test_old_prompts_are_unaffected_by_new_placeholders():
    res, prompts = run_synthetic(novelty=0.0, prompt="prompts/answerability_en_paper.txt")
    assert "{candidate_titles}" not in prompts[0] and "Titles of other documents" not in prompts[0]
    assert res.info["stop_reason"] == "max_iter" and len(prompts) == 4


def test_runner_uses_per_method_judge_prompt_and_records_it(tmp_path):
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, "plus_SJT", "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer())
    assert "Titles of other documents" in r.compressor.template
    r0 = Runner(cfg, "itercomp", "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer())
    assert "Titles of other documents" not in r0.compressor.template and "Decide if the Information" in r0.compressor.template
    r.run("tests/fixtures/tiny.jsonl", str(tmp_path / "sjt"), verbose=False)
    conf = json.load(open(tmp_path / "sjt" / "config.json", encoding="utf-8"))
    assert conf["params"]["judge_prompt"] == TITLES_PROMPT


def test_runner_accepts_prompt_key_from_cfg_prompts():
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf", "methods.plus_S.judge_prompt=judge_followup_en"])
    r = Runner(cfg, "plus_S", "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer())
    assert "Previous follow-up questions:" in r.compressor.template


@pytest.mark.parametrize("method", V2_METHODS)
def test_v2_methods_run_end_to_end(tmp_path, method):
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, method, "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer())
    summary = r.run("tests/fixtures/tiny.jsonl", str(tmp_path / method), verbose=False)
    rows = read_jsonl(str(tmp_path / method / "predictions.jsonl"))
    assert summary["n"] == 3 and len(rows) == 3
    for row in rows:
        assert 0 < row["ratio"] <= 1.0 and row["n_llm_calls"] >= 1
        assert all("n_picked" in step for step in row["trace"])


def test_final_v2_is_the_winning_rung_and_follows_the_language():
    """D21: itercomp_plus_v2 = plus_SJT; tiếng Việt chỉ đổi prompt."""
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])

    def runner(method, lang="en"):
        return Runner(cfg, method, "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer(), lang=lang)

    v2, sjt, vi = runner("itercomp_plus_v2"), runner("plus_SJT"), runner("itercomp_plus_v2", "vi")
    assert v2.params == sjt.params and v2.compressor.template == sjt.compressor.template
    assert vi.params["judge_prompt"] == "prompts/answerability_vi_titles.txt"
    assert {k: v for k, v in vi.params.items() if k != "judge_prompt"} == {k: v for k, v in v2.params.items() if k != "judge_prompt"}
    for t in (v2.compressor.template, vi.compressor.template):
        for name in ("question", "evidence", "candidate_titles", "previous_questions"):
            assert t.count("{" + name + "}") == 1
        for key in ("answer", "missing_information", "follow_up_question", "unanswerable"):
            assert f'"{key}"' in t
    assert "Câu hỏi:" in vi.compressor.template and cfg["methods"]["itercomp_plus_v2"]["judge_prompt"].count("{lang}") == 1


def test_final_v2_runs_on_vietnamese_config(tmp_path):
    seen = []

    def responder(prompt):  # judge tiếng Việt: vòng 1 hỏi tiếp, vòng 2 trả lời "không" (đáp án hợp lệ của câu có/không)
        if "follow_up_question" not in prompt:
            return "không"
        seen.append(prompt)
        first = prompt.split("(đã tìm kiếm):\n", 1)[1].startswith("(none)")
        return json.dumps({"answer": "unanswerable" if first else "không", "missing_information": "",
                           "follow_up_question": "Tài liệu nào nói về điều này?" if first else ""}, ensure_ascii=False)

    cfg = load_config("configs/vi.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, "itercomp_plus_v2", "vimqa", llm=MockLLM(responder), scorer=TfidfScorer(), lang="vi")
    assert r.run("tests/fixtures/tiny.jsonl", str(tmp_path / "vi"), verbose=False)["n"] == 3
    rows = read_jsonl(str(tmp_path / "vi" / "predictions.jsonl"))
    assert all(row["stop_reason"] == "answerable" and row["iterations"] == 2 for row in rows)
    assert len(seen) == 6 and all("Tiêu đề các tài liệu khác" in p and "{" + "candidate_titles}" not in p for p in seen)
    conf = json.load(open(tmp_path / "vi" / "config.json", encoding="utf-8"))
    assert conf["params"]["judge_prompt"] == "prompts/answerability_vi_titles.txt" and conf["params"]["percentile"] == 90


def test_make_tables_uses_v2_and_tolerates_a_missing_baseline(tmp_path):
    """Bảng chính lấy itercomp_plus_v2 làm "IterCOMP+ (ours)", v1 chỉ ở bảng ablation; thiếu raw thì không vỡ."""
    sys.path.insert(0, "scripts")
    import make_tables as mt

    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    for m in ("itercomp", "itercomp_plus", "itercomp_plus_v2"):
        Runner(cfg, m, "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer()).run(
            "tests/fixtures/tiny.jsonl", str(tmp_path / "musique" / m), verbose=False)
    main_tex = mt.main_table(str(tmp_path), ["musique"], "raw", "c", "l")
    assert main_tex.count("IterCOMP") == 1 and r"\itercompplus{} (ours)" in main_tex
    abl = mt.ablation_table(str(tmp_path))
    assert "+ both" in abl and r"\itercompplus{}" in abl
