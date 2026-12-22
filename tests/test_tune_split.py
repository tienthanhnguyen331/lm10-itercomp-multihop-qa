"""Tập tinh chỉnh (D19): rời tập đánh giá, tái lập được; luật chọn bậc (D20) và bảng tổng hợp."""
import glob
import json
import sys
import types

import pytest

sys.path.insert(0, "scripts")
import make_tune_split as mts  # noqa: E402
import tune_report as tr  # noqa: E402

from lm10.compressors.scorer import TfidfScorer  # noqa: E402
from lm10.llm import MockLLM  # noqa: E402
from lm10.pipeline import Runner, load_config  # noqa: E402
from lm10.utils import read_jsonl  # noqa: E402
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


def R(f1, ratio, n=300):
    return {"F1": f1, "Ratio": ratio, "n": n}


def ladder(**over):
    """Đối chứng: MuSiQue 40/42/43, HotpotQA 50/53/54 (k = 90/85/80). Mọi bậc đều có mặt."""
    res = {
        "itercomp": {"musique": R(40, 0.18), "hotpotqa": R(50, 0.14)},
        "itercomp_k85": {"musique": R(42, 0.26), "hotpotqa": R(53, 0.20)},
        "itercomp_k80": {"musique": R(43, 0.34), "hotpotqa": R(54, 0.26)},
        "plus_S": {"musique": R(41, 0.20), "hotpotqa": R(54, 0.20)},     # hơn 0.5 và 1.0
        "plus_SJ": {"musique": R(42, 0.22), "hotpotqa": R(55, 0.20)},    # hơn 1.0 và 2.0
        "plus_SJT": {"musique": R(45, 0.26), "hotpotqa": R(56, 0.23)},   # hơn 3.0 và 2.5
        "plus_SJTV": {"musique": R(60, 0.40), "hotpotqa": R(70, 0.25)},  # nhiều token hơn k = 80 ở MuSiQue
    }
    res.update(over)
    return res


def test_budget_f1_interpolates_and_never_rewards_extra_tokens():
    pts = [(0.26, 42.0), (0.18, 40.0), (0.34, 43.0)]
    assert tr.budget_f1(pts, 0.18) == 40.0 and tr.budget_f1(pts, 0.26) == 42.0
    assert tr.budget_f1(pts, 0.22) == pytest.approx(41.0) and tr.budget_f1(pts, 0.30) == pytest.approx(42.5)
    assert tr.budget_f1(pts, 0.10) == 40.0  # ít token hơn k = 90: vẫn phải hơn k = 90
    assert tr.budget_f1(pts, 0.35) is None  # không có mốc ở mức token này
    worse = [(0.18, 40.0), (0.26, 42.0), (0.34, 39.0)]  # tốn thêm token mà F1 giảm -> giữ mốc của k = 85
    assert tr.budget_f1(worse, 0.33) == 42.0


def test_decide_compares_at_the_same_token_budget():
    g = tr.matched_gain(ladder(), "plus_SJT")
    assert g["musique"] == pytest.approx(3.0) and g["hotpotqa"] == pytest.approx(2.5)
    best, passed, msg = tr.decide(ladder())
    assert (best, passed) == ("plus_SJT", True) and "+2.75" in msg  # SJTV F1 cao nhất nhưng vượt dải token nên bị loại


def test_decide_fails_when_gain_only_comes_from_extra_tokens():
    # hơn k = 90 tới 2.6 F1 nhưng IterCOMP ở cùng mức token cũng đạt gần như vậy
    same = {"musique": R(42.4, 0.26), "hotpotqa": R(53.4, 0.20)}
    best, passed, _ = tr.decide(ladder(plus_S=same, plus_SJ=same, plus_SJT=same, plus_SJTV=same))
    assert (best, passed) == ("plus_S", False)


def test_decide_tie_goes_to_fewer_components():
    res = ladder(plus_SJ={"musique": R(44.6, 0.26), "hotpotqa": R(55.8, 0.23)})  # hơn 2.45, SJT hơn 2.75 -> hoà
    assert tr.decide(res)[0] == "plus_SJ"


def test_decide_waits_for_controls_and_remaining_rungs():
    res = ladder()
    del res["itercomp_k80"]
    best, passed, msg = tr.decide(res)
    assert (best, passed) == (None, None) and "itercomp_k80" in msg
    res = ladder()
    del res["plus_SJ"]
    best, passed, msg = tr.decide(res)
    assert (best, passed) == ("plus_SJT", None) and "plus_SJ" in msg
    assert tr.decide({})[:2] == (None, None)
    over = {"musique": R(60, 0.40), "hotpotqa": R(70, 0.30)}
    assert tr.decide(ladder(plus_S=over, plus_SJ=over, plus_SJT=over, plus_SJTV=over))[:2] == (None, False)


def test_report_runs_on_real_prediction_files(tmp_path, monkeypatch, capsys):
    cfg = load_config("configs/default.yaml", ["scorer.type=tfidf"])
    root = tmp_path / "tune"
    for tag, method in [("itercomp", "itercomp"), ("itercomp_k85", "itercomp"), ("itercomp_k80", "itercomp"), ("plus_SJT", "plus_SJT")]:
        for ds in ("musique", "hotpotqa"):
            Runner(cfg, method, "tiny", llm=MockLLM(smoke_responder), scorer=TfidfScorer()).run(
                "tests/fixtures/tiny.jsonl", str(root / ds / tag), verbose=False)
    monkeypatch.setattr(sys, "argv", ["tune_report.py", "--root", str(root), "--n-boot", "200"])
    tr.main()
    text = (root / "REPORT.md").read_text(encoding="utf-8")
    assert "Kết luận theo luật D20" in text and "judge thấy tiêu đề" in text and "lượt chạy dở" not in text
    assert text.count("| musique |") == 4 and text.count("| hotpotqa |") == 4
    assert "Chưa kết luận" in text  # mới có 1/4 bậc

    # một lượt bị ngắt giữa chừng thì không được đem so
    p = root / "musique" / "plus_SJT" / "predictions.jsonl"
    p.write_text(p.read_text(encoding="utf-8").splitlines()[0] + "\n", encoding="utf-8")
    tr.main()
    text = (root / "REPORT.md").read_text(encoding="utf-8")
    assert "plus_SJT/musique (1/3 câu)" in text and text.count("| musique |") == 3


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


def fake_hub(monkeypatch, repo_files, local_files):
    """Giả huggingface_hub: list_repo_files trả repo_files; hf_hub_download trả đường dẫn local_files[tên file]."""
    mod = types.ModuleType("huggingface_hub")
    mod.HfApi = lambda: types.SimpleNamespace(list_repo_files=lambda repo, repo_type=None: repo_files)
    mod.hf_hub_download = lambda repo, filename, repo_type=None: local_files[filename]
    monkeypatch.setitem(sys.modules, "huggingface_hub", mod)


def test_hub_fallback_picks_the_validation_file_of_the_requested_config(tmp_path, monkeypatch):
    val = tmp_path / "val.jsonl"
    val.write_text("\n".join(json.dumps({"id": f"v{i}", "x": "é"}) for i in range(3)) + "\n", encoding="utf-8")
    other = tmp_path / "other.jsonl"
    other.write_text('{"id": "wrong"}\n', encoding="utf-8")
    fake_hub(monkeypatch, ["README.md", "answerable/train-0.jsonl", "answerable/validation-0.jsonl", "full/validation-0.jsonl"],
             {"answerable/validation-0.jsonl": str(val), "full/validation-0.jsonl": str(other)})
    monkeypatch.chdir(tmp_path)
    path = mts.hub_download_raw("some/repo", "validation", "answerable")
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    assert [r["id"] for r in rows] == ["v0", "v1", "v2"] and rows[0]["x"] == "é"


def test_hub_fallback_reads_parquet_with_nested_columns(tmp_path, monkeypatch):
    pa = pytest.importorskip("pyarrow")
    pq = pytest.importorskip("pyarrow.parquet")
    table = pa.table({"id": ["a", "b"], "paragraphs": [[{"idx": 0, "title": "T", "paragraph_text": "Hello.", "is_supporting": True}],
                                                         [{"idx": 0, "title": "U", "paragraph_text": "Bye.", "is_supporting": False}]]})
    pq.write_table(table, str(tmp_path / "d.parquet"))
    fake_hub(monkeypatch, ["data/validation-00000-of-00001.parquet"], {"data/validation-00000-of-00001.parquet": str(tmp_path / "d.parquet")})
    monkeypatch.chdir(tmp_path)
    path = mts.hub_download_raw("some/repo")
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    assert [r["id"] for r in rows] == ["a", "b"] and rows[0]["paragraphs"][0]["paragraph_text"] == "Hello."


def test_hub_fallback_raises_when_no_split_file(tmp_path, monkeypatch):
    fake_hub(monkeypatch, ["README.md", "train-0.parquet"], {})
    monkeypatch.chdir(tmp_path)
    with pytest.raises(FileNotFoundError):
        mts.hub_download_raw("some/repo")


@pytest.mark.parametrize("ds", ["musique", "hotpotqa"])
def test_committed_tune_split_is_disjoint_from_eval_sets(ds):
    tune_files = sorted(glob.glob(f"data/processed/{ds}_tune*.ids.txt"))
    if not tune_files:
        pytest.skip("chưa có tập tinh chỉnh trong data/processed (xem D19)")
    eval_ids = set()
    for f in glob.glob(f"data/processed/{ds}_dev*.ids.txt"):
        eval_ids |= set(mts.read_ids(f))
    assert len(eval_ids) >= 500
    for f in tune_files:
        ids = mts.read_ids(f)
        assert ids and len(ids) == len(set(ids)) and not (set(ids) & eval_ids)
        assert [r["id"] for r in read_jsonl(f.replace(".ids.txt", ".jsonl"))] == ids
