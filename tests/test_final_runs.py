"""Các lượt kiểm tra cuối (D27): cách chấm điểm theo bài báo, ViMQA đủ split, Single-pass cùng mức token, đo chi phí."""
import csv
import json
import os
import subprocess
import sys

import pytest

from lm10.compressors.baselines import cache_key, segment_texts, select_by_percentile
from lm10.compressors.scorer import Scorer, TfidfScorer, dual_scores
from lm10.data import flatten_segments, load_dataset
from lm10.llm import MockLLM
from lm10.pipeline import Runner, load_config
from lm10.utils import percentile, read_jsonl, write_jsonl
from test_itercomp_v2 import FOLLOWUPS, synthetic_sample
from test_pipeline_smoke import responder

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))


class FixedScorer(Scorer):
    """Điểm cho sẵn, thang của hai điểm khác hẳn nhau để thấy rõ tác dụng của chuẩn hoá."""

    def __init__(self, sem, lex):
        self.sem, self.lex, self.keys = sem, lex, []

    def scores(self, query, segments, cache_key=None):
        self.keys.append(cache_key)
        return list(self.sem), list(self.lex)


# ------------------------------------------------------------------ cách chấm điểm và ngưỡng
def test_raw_scores_follow_the_formula_in_the_paper():
    scorer = FixedScorer([0.8, 0.6, 0.7], [0.1, 0.3, 0.0])
    raw = dual_scores(scorer, "q", ["a", "b", "c"], 0.6, normalize=False)
    assert raw == pytest.approx([0.6 * 0.8 + 0.4 * 0.1, 0.6 * 0.6 + 0.4 * 0.3, 0.6 * 0.7])
    assert dual_scores(scorer, "q", ["a", "b", "c"], 0.6) == pytest.approx([0.6 + 0.4 / 3, 0.4, 0.3])  # mặc định: min-max
    assert max(range(3), key=raw.__getitem__) == 0


def test_inclusive_threshold_keeps_the_sentence_on_the_percentile():
    scores = [float(i) for i in range(11)]  # phân vị 90 rơi đúng vào điểm 9
    assert percentile(scores, 90) == 9.0
    assert select_by_percentile(scores, 90) == {10}
    assert select_by_percentile(scores, 90, inclusive=True) == {9, 10}


def test_scorer_cache_separates_texts_with_and_without_titles():
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    seen = {}
    for m in ("itercomp", "itercomp_literal"):
        n = len(flatten_segments(synthetic_sample()))
        scorer = FixedScorer([0.1 * (i % 7) for i in range(n)], [0.0] * n)
        r = Runner(cfg, m, "tiny", llm=MockLLM(responder), scorer=scorer)
        r.compressor.compress(synthetic_sample())
        seen[m] = set(scorer.keys)
    assert seen["itercomp"] == {"syn-1|title"} and seen["itercomp_literal"] == {"syn-1|plain"}


def test_variants_change_only_the_documented_choices():
    methods = load_config("configs/default.yaml")["methods"]
    base = {k: v for k, v in methods["itercomp"].items() if k in ("lam", "percentile", "max_iter", "use_answerability")}
    raw, literal = methods["itercomp_raw_scores"], methods["itercomp_literal"]
    assert raw == {"base": "itercomp", **base, "normalize": False}
    assert literal == {**raw, "score_with_title": False, "inclusive": True}
    assert methods["itercomp_plus_v2_raw_scores"] == {**methods["itercomp_plus_v2"], "normalize": False}


@pytest.mark.parametrize("method", ["itercomp_raw_scores", "itercomp_literal", "itercomp_plus_v2_raw_scores"])
def test_variants_run_end_to_end(tmp_path, method):
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, method, "tiny", llm=MockLLM(responder), scorer=TfidfScorer())
    assert r.run("tests/fixtures/tiny.jsonl", str(tmp_path / method), verbose=False)["n"] == 3
    saved = json.load(open(tmp_path / method / "config.json", encoding="utf-8"))["params"]
    assert saved["normalize"] is False


# ------------------------------------------------------------------ đối chứng 2x2 tiếng Việt
def test_vietnamese_controls_use_vietnamese_prompts():
    cfg = load_config("configs/vi.yaml", ["scorer.type=tfidf"])
    want = {"itercomp_history": "prompts/answerability_vi_paper_history.txt",
            "itercomp_no_judge_nohistory": "prompts/followup_only_vi_nohistory.txt"}
    for method, prompt in want.items():
        prompts = []

        def reply(p):
            prompts.append(p)
            return json.dumps({"answer": "unanswerable", "follow_up_question": (FOLLOWUPS + ["Zeta?"])[len(prompts) - 1]})

        r = Runner(cfg, method, "vimqa", llm=MockLLM(reply), scorer=TfidfScorer(), lang="vi")
        r.compressor.compress(synthetic_sample())
        assert r.params["judge_prompt"] == prompt
        assert all(p.startswith("Bạn đang") for p in prompts)
        assert (FOLLOWUPS[0] in prompts[1]) == (method == "itercomp_history")


def test_vietnamese_pairs_differ_only_by_the_history_lines():
    read = lambda name: open(f"prompts/{name}.txt", encoding="utf-8").read().splitlines()
    for without, with_history in [("answerability_vi_paper", "answerability_vi_paper_history"),
                                  ("followup_only_vi_nohistory", "followup_only_vi")]:
        extra = [line for line in read(with_history) if line not in read(without)]
        assert extra == ["Các câu hỏi phụ đã hỏi trước đó:", "{previous_questions}",
                         "- Không lặp lại Câu hỏi gốc hay Các câu hỏi phụ đã hỏi trước đó; hãy hỏi về thực thể, bước suy luận "
                         "hoặc chi tiết bổ sung khác."]


# ------------------------------------------------------------------ ViMQA: số bước, kiểm tra dữ liệu cũ
def vimqa_raw(i, n_gold):
    titles = [f"Đoạn {i}-{k}" for k in range(3)]
    return {"_id": f"v{i}", "question": f"Câu hỏi {i}?", "answer": "đúng" if i % 2 else f"Đáp án {i}", "type": "bridge",
            "supporting_facts": [[t, 0] for t in titles[:n_gold]],
            "context": [[t, [f"Câu {i} nói về {t}.", "Câu phụ không liên quan."]] for t in titles]}


def test_vimqa_hops_count_gold_passages_and_old_files_can_be_fixed(tmp_path, monkeypatch, capsys):
    import fix_vimqa_hops

    raw = tmp_path / "raw.jsonl"
    write_jsonl(str(raw), [vimqa_raw(0, 1), vimqa_raw(1, 2)])
    samples = load_dataset("vimqa", str(raw))
    assert [s["hops"] for s in samples] == [1, 2]

    data, run = tmp_path / "data.jsonl", tmp_path / "out" / "raw" / "predictions.jsonl"
    write_jsonl(str(data), samples)
    write_jsonl(str(run), [{"id": "v0", "hops": 2, "f1": 0.5}, {"id": "v1", "hops": 2, "f1": 1.0}])
    monkeypatch.setattr(sys, "argv", ["x", "--data", str(data), "--root", str(tmp_path / "out")])
    fix_vimqa_hops.main()
    assert read_jsonl(str(run)) == [{"id": "v0", "hops": 1, "f1": 0.5}, {"id": "v1", "hops": 2, "f1": 1.0}]
    fix_vimqa_hops.main()
    assert "sửa 0 dòng" in capsys.readouterr().out.splitlines()[-1]


def test_prepare_data_refuses_when_old_samples_changed(tmp_path):
    rows = [vimqa_raw(i, 1 + i % 2) for i in range(4)]
    raw, old = tmp_path / "raw.jsonl", tmp_path / "old.jsonl"
    write_jsonl(str(raw), rows)
    kept = load_dataset("vimqa", str(raw))[:2]
    kept[0]["hops"] = 2  # file cũ gán cứng hops = 2: không tính là khác
    write_jsonl(str(old), kept)
    cmd = [sys.executable, "scripts/prepare_data.py", "--dataset", "vimqa", "--input", str(raw), "--n", "0",
           "--output", str(tmp_path / "full.jsonl"), "--check-against", str(old)]
    ok = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    assert ok.returncode == 0 and "giống từng chữ" in ok.stdout and len(read_jsonl(str(tmp_path / "full.jsonl"))) == 4
    kept[1]["question"] += " (đổi)"
    write_jsonl(str(old), kept)
    os.remove(tmp_path / "full.jsonl")
    bad = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    assert bad.returncode != 0 and not (tmp_path / "full.jsonl").exists()


# ------------------------------------------------------------------ Single-pass cùng mức token
def write_run(tmp_path, method, cfg=None, data="tests/fixtures/tiny.jsonl", lang="en", dataset="tiny"):
    cfg = cfg or load_config("configs/default.yaml", ["scorer.type=tfidf"])
    r = Runner(cfg, method, dataset, llm=MockLLM(responder), scorer=TfidfScorer(), lang=lang)
    r.run(data, str(tmp_path / dataset / method), verbose=False)


def test_match_picks_the_largest_k_that_keeps_at_least_the_target_tokens(tmp_path, monkeypatch, capsys):
    import match_single_pass as mp
    from lm10.compressors.base import render_context
    from lm10.utils import TokenCounter

    write_run(tmp_path, "itercomp_plus_v2")
    argv = ["x", "--dataset", "tiny", "--out-root", str(tmp_path), "--set", "llm.type=mock", "--set", "scorer.type=tfidf"]
    monkeypatch.setattr(sys, "argv", argv)
    mp.main()
    note = json.load(open(tmp_path / "tiny" / "single_pass_matched" / "match.json", encoding="utf-8"))
    rows = read_jsonl(str(tmp_path / "tiny" / "single_pass_matched" / "predictions.jsonl"))
    target = read_jsonl(str(tmp_path / "tiny" / "itercomp_plus_v2" / "predictions.jsonl"))
    mean = lambda rs: sum(r["ratio"] for r in rs) / len(rs)
    assert len(rows) == 3 and mean(rows) >= mean(target) and mean(rows) == pytest.approx(note["ratio"])

    samples, count = read_jsonl("tests/fixtures/tiny.jsonl"), TokenCounter()
    raw = {s["id"]: count(render_context(s)) for s in samples}
    scored = mp.score_samples(samples, TfidfScorer(), {"lam": 0.6})
    assert note["k"] == 95 or mp.mean_ratio(scored, note["k"] + 1, count, raw) < note["target_ratio"]
    mp.main()  # chạy lại: không lỗi, không chạy trùng
    assert len(read_jsonl(str(tmp_path / "tiny" / "single_pass_matched" / "predictions.jsonl"))) == 3


def test_match_stops_when_the_target_run_is_incomplete(tmp_path, monkeypatch):
    import match_single_pass as mp

    write_run(tmp_path, "itercomp_plus_v2")
    path = tmp_path / "tiny" / "itercomp_plus_v2" / "predictions.jsonl"
    write_jsonl(str(path), read_jsonl(str(path))[:2])
    monkeypatch.setattr(sys, "argv", ["x", "--dataset", "tiny", "--out-root", str(tmp_path), "--set", "scorer.type=tfidf"])
    with pytest.raises(SystemExit, match="thiếu 1/3"):
        mp.main()


# ------------------------------------------------------------------ đo chi phí bằng cách phát lại
def test_replay_rebuilds_every_context_and_counts_the_real_prompts(tmp_path, monkeypatch):
    import replay_cost

    methods = ["raw", "single_pass", "itercomp", "itercomp_history", "itercomp_no_judge", "itercomp_no_judge_nohistory",
               "itercomp_plus_v2", "itercomp_literal"]
    truth = {}
    for m in methods:
        prompts = []

        def reply(p):
            prompts.append(p)
            return responder(p)

        cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
        Runner(cfg, m, "tiny", llm=MockLLM(reply), scorer=TfidfScorer()).run(
            "tests/fixtures/tiny.jsonl", str(tmp_path / "tiny" / m), verbose=False)
        truth[m] = prompts
    monkeypatch.setattr(sys, "argv", ["x", "--datasets", "tiny", "--root", str(tmp_path), "--set", "scorer.type=tfidf",
                                      "--methods", *methods])
    replay_cost.main()
    rows = {r["method"]: r for r in csv.DictReader(open(tmp_path / "cost_tiny.csv", encoding="utf-8"))}
    from lm10.utils import TokenCounter

    count = TokenCounter()
    for m in methods:
        assert float(rows[m]["total_tokens"]) == pytest.approx(sum(map(count, truth[m])) / 3, abs=0.1), m
        assert float(rows[m]["llm_calls"]) == pytest.approx(len(truth[m]) / 3, abs=0.01)
        if m not in ("raw", "single_pass"):
            assert float(rows[m]["same_context"]) == 1.0
    assert float(rows["raw"]["vs_raw"]) == 1.0 and float(rows["raw"]["judge_tokens"]) == 0


# ------------------------------------------------------------------ luật đọc kết quả
def fake(ids, f1, gold=1):
    return [{"id": i, "f1": f1(i), "ratio": 0.2, "compressed_context": "\n\n".join(["Title: x\ny"] * (gold(i) if callable(gold) else gold))}
            for i in ids]


def test_rules_confirm_only_on_new_multi_passage_questions(tmp_path, monkeypatch):
    import final_checks as fc

    old = [f"o{i}" for i in range(40)]
    new = [f"n{i}" for i in range(60)]
    ids_file = tmp_path / "old.txt"
    ids_file.write_text("\n".join(old) + "\n", encoding="utf-8")
    monkeypatch.setattr(fc, "OLD_VIMQA_IDS", str(ids_file))
    gold = lambda i: 2 if int(i[1:]) % 2 else 1
    plus = lambda i: 0.8 if gold(i) == 2 else 0.4
    for m, f in (("itercomp", lambda i: 0.5), ("itercomp_plus_v2", plus), ("oracle", lambda i: 1.0)):
        write_jsonl(str(tmp_path / "vimqa" / m / "predictions.jsonl"), fake(old + new, f, gold))
    out = []
    fc.part_a(fc.Runs(str(tmp_path)), out)
    text = "\n".join(out)
    assert "60 câu mới" in text and "XÁC NHẬN" in text and "n = 30" in text and "thêm vòng có hại" in text

    write_jsonl(str(tmp_path / "vimqa" / "itercomp_plus_v2" / "predictions.jsonl"), fake(old + new, lambda i: 0.5, gold))
    out = []
    fc.part_a(fc.Runs(str(tmp_path)), out)
    assert "KHÔNG xác nhận được" in "\n".join(out)


def test_rules_report_missing_runs_instead_of_crashing(tmp_path):
    import final_checks as fc

    out = []
    runs = fc.Runs(str(tmp_path))
    fc.part_a(runs, out), fc.part_b(runs, out), fc.part_c(runs, out), fc.part_d(str(tmp_path), out)
    assert "chưa có" in "\n".join(out)


def test_one_weak_variant_is_enough_to_withhold_the_claim(tmp_path):
    import final_checks as fc

    ids = [f"q{i}" for i in range(50)]
    for m, v in (("itercomp", 0.3), ("itercomp_raw_scores", 0.6), ("itercomp_literal", 0.3), ("itercomp_plus_v2", 0.6)):
        write_jsonl(str(tmp_path / "musique" / m / "predictions.jsonl"), fake(ids, lambda i, v=v: v))
    out = []
    fc.part_b(fc.Runs(str(tmp_path)), out)
    first = "\n".join(out).split("- 2wiki")[0]
    assert "KHÔNG hơn có ý nghĩa" in first and "hơn mọi cách cài" not in first


def test_default_config_points_to_the_full_vimqa_split_and_segments_keep_titles():
    assert load_config("configs/vi.yaml")["data"]["vimqa"] == "data/processed/vimqa_dev_full.jsonl"
    segs = flatten_segments(synthetic_sample())
    assert segment_texts(segs, True)[0].startswith("Doc0: ") and not segment_texts(segs, False)[0].startswith("Doc0: ")
    assert cache_key({"id": "a"}, True) != cache_key({"id": "a"}, False)
