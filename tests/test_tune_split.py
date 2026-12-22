"""Tập tinh chỉnh (D19): rời tập đánh giá, tái lập được; luật chọn bậc và bảng tổng hợp."""
import json
import sys

import pytest

sys.path.insert(0, "scripts")
import make_tune_split as mts  # noqa: E402
import tune_report as tr  # noqa: E402

from lm10.compressors.scorer import TfidfScorer  # noqa: E402
from lm10.llm import MockLLM  # noqa: E402
from lm10.pipeline import Runner, load_config  # noqa: E402
from test_pipeline_smoke import responder as smoke_responder  # noqa: E402


def fake(n):
    return [{"id": f"q{i}"} for i in range(n)]


def test_split_is_disjoint_deterministic_and_keeps_order():
    samples, excl = fake(100), {f"q{i}" for i in range(0, 100, 3)}
    a, pool = mts.build_tune_split(samples, excl, 20, 7)
    b, _ = mts.build_tune_split(samples, excl, 20, 7)
    c, _ = mts.build_tune_split(samples, excl, 20, 8)
    ids = [s["id"] for s in a]
    assert ids == [s["id"] for s in b] and ids != [s["id"] for s in c]
    assert len(a) == 20 and pool == 66 and not (set(ids) & excl)
    assert [int(i[1:]) for i in ids] == sorted(int(i[1:]) for i in ids)


def test_split_raises_when_pool_too_small():
    with pytest.raises(ValueError):
        mts.build_tune_split(fake(30), {f"q{i}" for i in range(20)}, 15, 7)


def test_split_excludes_the_committed_eval_ids(tmp_path):
    ids_file = "data/processed/musique_dev500.ids.txt"
    eval_ids = mts.read_ids(ids_file)
    assert len(eval_ids) == 500 and len(set(eval_ids)) == 500
    samples = [{"id": i} for i in eval_ids] + [{"id": f"extra{i}"} for i in range(800)]
    sub, pool = mts.build_tune_split(samples, eval_ids, 300, 7)
    assert pool == 800 and len(sub) == 300 and not ({s["id"] for s in sub} & set(eval_ids))
    p = tmp_path / "ids.txt"
    p.write_text("a\n\n b \n", encoding="utf-8")
    assert mts.read_ids(str(p)) == ["a", "b"]


def R(f1, ratio):
    return {"F1": f1, "Ratio": ratio}


def ladder(**over):
    res = {
        "itercomp": {"musique": R(40, 0.18), "hotpotqa": R(50, 0.14)},
        "itercomp_k85": {"musique": R(41, 0.26), "hotpotqa": R(52, 0.20)},
        "plus_S": {"musique": R(42, 0.22), "hotpotqa": R(56, 0.17)},
        "plus_SJT": {"musique": R(43, 0.24), "hotpotqa": R(57, 0.18)},
        "plus_SJTV": {"musique": R(44, 0.30), "hotpotqa": R(58, 0.20)},  # vượt trần Ratio
    }
    res.update(over)
    return res


def test_decide_picks_best_eligible_rung_and_requires_both_controls():
    best, passed, _ = tr.decide(ladder())
    assert best == "plus_SJT" and passed is True  # TB 50.0 > 45.0 (IterCOMP) và > 46.5 (k=85); SJTV bị loại vì Ratio
    best, passed, _ = tr.decide(ladder(itercomp_k85={"musique": R(48, 0.26), "hotpotqa": R(53, 0.20)}))
    assert best == "plus_SJT" and passed is False  # đối chứng k=85 mạnh hơn nhiều -> không đạt
    res = ladder()
    del res["itercomp_k85"]
    assert tr.decide(res)[:2] == ("plus_SJT", None)  # thiếu đối chứng -> chưa kết luận


def test_decide_tie_goes_to_fewer_components_and_handles_empty():
    res = ladder(plus_SJ={"musique": R(42.6, 0.21), "hotpotqa": R(57.2, 0.17)})  # TB 49.9 so với SJT 50.0 -> hoà
    assert tr.decide(res)[0] == "plus_SJ"
    assert tr.decide({"itercomp": ladder()["itercomp"]})[:2] == (None, False)
    assert tr.decide({})[:2] == (None, None)


def test_report_runs_on_real_prediction_files(tmp_path, monkeypatch, capsys):
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    root = tmp_path / "tune"
    for tag, method in [("itercomp", "itercomp"), ("itercomp_k85", "itercomp"), ("plus_SJT", "plus_SJT")]:
        for ds in ("musique", "hotpotqa"):
            Runner(cfg, method, "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer()).run(
                "tests/fixtures/tiny.jsonl", str(root / ds / tag), verbose=False)
    monkeypatch.setattr(sys, "argv", ["tune_report.py", "--root", str(root), "--n-boot", "200"])
    tr.main()
    text = (root / "REPORT.md").read_text(encoding="utf-8")
    assert "Kết luận theo luật D19" in text and "judge thấy tiêu đề" in text
    assert text.count("| musique |") >= 3 and text.count("| hotpotqa |") >= 3


def test_main_end_to_end_on_a_local_raw_file(tmp_path, monkeypatch):
    raw = [{"_id": f"h{i}", "question": f"Question {i}?", "answer": f"a{i}", "type": "bridge", "level": "hard",
            "supporting_facts": [["T0", 0]], "context": [["T0", [f"Fact {i}.", "More."]], ["T1", ["Other."]]]} for i in range(60)]
    (tmp_path / "raw.json").write_text(json.dumps(raw), encoding="utf-8")
    eval_ids = [f"h{i}" for i in range(0, 60, 2)]
    (tmp_path / "eval.ids.txt").write_text("\n".join(eval_ids) + "\n", encoding="utf-8")
    out = tmp_path / "out" / "hotpotqa_tune20.jsonl"
    monkeypatch.setattr(sys, "argv", ["make_tune_split.py", "--dataset", "hotpotqa", "--input", str(tmp_path / "raw.json"),
                                      "--eval-ids", str(tmp_path / "eval.ids.txt"), "--n", "20", "--output", str(out),
                                      "--ids-copy-dir", str(tmp_path / "copy")])
    mts.main()
    ids = mts.read_ids(str(out.with_suffix(".ids.txt")))
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    assert [r["id"] for r in rows] == ids and len(ids) == 20 and not (set(ids) & set(eval_ids))
    assert mts.read_ids(str(tmp_path / "copy" / "hotpotqa_tune20.ids.txt")) == ids
