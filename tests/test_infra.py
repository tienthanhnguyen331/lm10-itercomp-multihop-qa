"""Hạ tầng chạy trên Kaggle/Colab: chạy song song, pha 2 reader, kiểm định, config kế thừa."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from lm10.compressors.scorer import TfidfScorer
from lm10.llm import MockLLM
from lm10.pipeline import Runner, fill_reader, load_config
from lm10.utils import read_jsonl
from test_pipeline_smoke import responder

sys.path.insert(0, "scripts")


@pytest.fixture
def cfg():
    return load_config("configs/default.yaml", ["scorer.type=tfidf"])


def _rows(path):
    return {r["id"]: r for r in read_jsonl(os.path.join(path, "predictions.jsonl"))}


def test_workers_give_same_results(cfg, tmp_path):
    for w in (1, 4):
        Runner(cfg, "itercomp", "tiny", llm=MockLLM(responder), scorer=TfidfScorer()).run(
            "tests/fixtures/tiny.jsonl", str(tmp_path / f"w{w}"), verbose=False, workers=w)
    a, b = _rows(tmp_path / "w1"), _rows(tmp_path / "w4")
    assert a.keys() == b.keys()
    for k in a:
        for field in ("pred", "f1", "ratio", "iterations", "stop_reason", "compressed_context"):
            assert a[k][field] == b[k][field], (k, field)


def test_fill_reader_after_no_reader(cfg, tmp_path):
    out = tmp_path / "sp"
    Runner(cfg, "single_pass", "tiny", llm=MockLLM(responder), scorer=TfidfScorer(), use_reader=False).run(
        "tests/fixtures/tiny.jsonl", str(out), verbose=False)
    assert all(r["em"] is None for r in _rows(out).values())
    summary = fill_reader(cfg, str(out / "predictions.jsonl"), llm=MockLLM(responder), workers=2, verbose=False)
    rows = _rows(out)
    assert all(r["em"] is not None and r["n_llm_calls"] == 1 for r in rows.values())
    assert summary["n"] == 3 and summary["F1"] is not None
    # chạy lại không gọi LLM thêm lần nào
    llm = MockLLM(responder)
    fill_reader(cfg, str(out / "predictions.jsonl"), llm=llm, verbose=False)
    assert llm.n_calls == 0


def test_paired_bootstrap():
    from significance import paired_bootstrap

    a = {str(i): 0.0 for i in range(200)}
    b = {str(i): (1.0 if i % 2 else 0.0) for i in range(200)}  # b hơn a 0.5 ở mọi lần lấy mẫu trung bình
    r = paired_bootstrap(a, b, n_boot=2000)
    assert r["n"] == 200 and abs(r["diff"] - 0.5) < 1e-9 and r["lo"] > 0 and r["p"] < 0.01
    same = paired_bootstrap(a, a, n_boot=500)
    assert same["diff"] == 0 and same["lo"] <= 0 <= same["hi"]


def test_vi_config_extends_default():
    vi = load_config("configs/vi.yaml")
    base = load_config("configs/default.yaml")
    assert vi["llm"]["model"] == "Qwen/Qwen2.5-7B-Instruct"
    assert vi["llm"]["base_url"] == base["llm"]["base_url"]
    assert vi["methods"] == base["methods"]


def _bash_usable():
    exe = shutil.which("bash")
    if not exe:
        return False
    try:
        return subprocess.run([exe, "-c", "exit 0"], capture_output=True, timeout=30).returncode == 0
    except Exception:
        return False


# Trên Windows, `bash` thường là bản WSL chưa cài distro -> không chạy được. Các script .sh chỉ chạy trên
# Kaggle/Colab (Linux) nên bỏ qua test này ở máy đó; GitHub/Kaggle vẫn kiểm được.
@pytest.mark.skipif(not _bash_usable(), reason="máy này không có bash chạy được (thường gặp trên Windows)")
def test_shell_scripts_syntax():
    for f in ("scripts/start_vllm.sh", "scripts/push_results.sh", "scripts/run_ablation.sh"):
        r = subprocess.run(["bash", "-n", f], capture_output=True, text=True)
        assert r.returncode == 0, f"{f}: {r.stderr}"
        with open(f, "rb") as fh:
            assert b"\r\n" not in fh.read(), f"{f} có xuống dòng Windows (CRLF), bash trên Kaggle sẽ lỗi"


def test_notebook_is_valid_json():
    nb = json.load(open("notebooks/lm10_run.ipynb", encoding="utf-8"))
    assert nb["nbformat"] == 4 and len(nb["cells"]) >= 9


def test_agreement_kappa(tmp_path):
    import csv

    from agreement import cohen_kappa

    po, k = cohen_kappa(["E1", "E1", "E5", "E6"], ["E1", "E1", "E5", "E6"])
    assert po == 1.0 and k == 1.0
    po, k = cohen_kappa(["E1", "E5", "E1", "E5"], ["E1", "E1", "E5", "E5"])
    assert po == 0.5 and abs(k) < 1e-9

    cols = ["id", "error_code", "note"]
    for name, rows in [("a.csv", [("q1", "E1"), ("q2", "E5"), ("q3", "")]),
                       ("b.csv", [("q2", "E5"), ("q3", "E2"), ("q4", "E6")])]:
        with open(tmp_path / name, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for i, c in rows:
                w.writerow([i, c, ""])
    # PYTHONIOENCODING=cp1252 giả lập Windows khi output đi vào pipe: script phải tự chuyển sang UTF-8
    env = {**os.environ, "PYTHONIOENCODING": "cp1252"}
    r = subprocess.run([sys.executable, "scripts/agreement.py", str(tmp_path / "a.csv"), str(tmp_path / "b.csv")],
                       capture_output=True, encoding="utf-8", errors="replace", env=env)
    assert r.returncode == 0, r.stderr
    out = r.stdout
    assert "Mẫu chồng: 1" in out and "E6" in out


def test_prompts_in_config_exist_and_have_placeholders():
    cfg = load_config("configs/default.yaml", [])
    for key, path in cfg["prompts"].items():
        text = open(path, encoding="utf-8").read()
        need = ("{question}", "{evidence}") if key.startswith("judge") else ("{question}", "{context}")
        assert all(x in text for x in need), (key, path)


def test_is_answerable_labels():
    from lm10.compressors.itercomp import is_answerable
    assert is_answerable("answerable") and is_answerable("Answerable.") and is_answerable("Walt Disney")
    for a in ("unanswerable", "Unanswerable because the director is unknown", "answerable or unanswerable",
              "không trả lời được", None, ""):
        assert not is_answerable(a), a
