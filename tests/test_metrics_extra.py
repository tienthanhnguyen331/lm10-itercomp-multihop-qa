"""Test bổ sung cho độ đo (S1.18).  Owner: TV4.

Mỗi test ghi lại hành vi HIỆN TẠI của src/lm10/metrics.py cho các ca dễ gây tranh cãi,
để báo cáo nói rõ cách chấm điểm và để không ai vô tình đổi độ đo giữa chừng.
"""
import unicodedata

import pytest

from lm10.metrics import (aggregate, answer_in_context, compression_ratio, evidence_recall,
                          exact_match, f1_score, normalize_answer)


def test_so_co_dau_phay_duoc_coi_la_bang_nhau():
    # dấu câu bị bỏ khi chuẩn hoá -> "1,000" thành "1000"
    assert exact_match("1,000", ["1000"]) == 1.0


def test_so_thap_phan_mat_dau_cham():
    # hệ quả của việc bỏ dấu câu: "3.5" thành "35" -> vẫn khớp chính nó, nhưng khớp nhầm "35"
    assert exact_match("3.5", ["35"]) == 1.0


def test_ngay_thang_khac_thu_tu():
    # EM = 0 vì chuỗi khác nhau; F1 = 1 vì F1 so túi từ, không xét thứ tự
    assert exact_match("March 3, 1990", ["3 March 1990"]) == 0.0
    assert f1_score("March 3, 1990", ["3 March 1990"]) == 1.0


def test_ngay_thang_thieu_nam():
    assert f1_score("March 3", ["March 3, 1990"]) == pytest.approx(0.8)


def test_lay_max_tren_cac_bi_danh():
    assert exact_match("NYC", ["New York City", "NYC"]) == 1.0
    assert f1_score("New York", ["New York City", "NYC"]) == pytest.approx(0.8)


def test_mao_tu_chi_bo_o_tieng_anh():
    assert normalize_answer("The Beatles", "en") == "beatles"
    assert normalize_answer("The Beatles", "vi") == "the beatles"


def test_du_doan_rong():
    assert exact_match("", ["Paris"]) == 0.0
    assert f1_score("", ["Paris"]) == 0.0


def test_khoang_trang_va_hoa_thuong():
    assert exact_match("  new   YORK  ", ["New York"]) == 1.0


def test_dau_cau_unicode():
    # dấu ngoặc kép cong, gạch ngang dài, dấu ba chấm đều là dấu câu Unicode -> bị bỏ
    assert normalize_answer("“Hà Nội”…", "vi") == "hà nội"
    assert exact_match("Jean–Paul", ["JeanPaul"]) == 1.0


def test_tieng_viet_nfd_bang_nfc():
    s = "Thành phố Hồ Chí Minh"
    assert exact_match(unicodedata.normalize("NFD", s), [s], lang="vi") == 1.0


def test_co_khong_tieng_viet():
    assert exact_match("Đúng.", ["đúng"], lang="vi") == 1.0
    assert f1_score("đúng", ["không"], lang="vi") == 0.0
    # "không" trong một cụm dài không bị coi là câu trả lời có/không
    assert f1_score("Không quân", ["không quân nhân dân"], lang="vi") == pytest.approx(2 / 3)


def test_yes_no_phai_khop_tuyet_doi():
    assert f1_score("yes", ["yes"]) == 1.0
    assert f1_score("no", ["no way"]) == 0.0


def test_answer_in_context_khop_ca_tu():
    # khớp theo từ nguyên vẹn, không khớp một phần từ
    assert answer_in_context(["Ann"], "Anna Kovac directed it.") == 0.0
    assert answer_in_context(["Anna Kovac"], "Directed by Anna Kovac.") == 1.0


def test_so_phan_tram_va_tien_te():
    # dấu %, $ là dấu câu ASCII -> bị bỏ khi chuẩn hoá
    assert exact_match("50%", ["50"]) == 1.0
    assert exact_match("$1,200", ["1200"]) == 1.0
    assert exact_match("1.000", ["1000"], lang="vi") == 1.0


def test_ngay_thang_tieng_viet_va_iso():
    # dấu gạch ngang / gạch chéo bị bỏ thành chuỗi liền
    assert normalize_answer("1990-03-03") == "19900303"
    assert normalize_answer("2/9/1945", lang="vi") == "291945"
    # tiếng Việt: thêm từ "ngày" giảm precision nhưng vẫn có F1 cao
    assert f1_score("ngày 2 tháng 9 năm 1945", ["2 tháng 9 năm 1945"], lang="vi") == pytest.approx(10 / 11)


def test_nhieu_bi_danh_tieng_viet_va_danh_sach_rong():
    golds = ["TP.HCM", "Thành phố Hồ Chí Minh", "Sài Gòn"]
    assert exact_match("Sài Gòn", golds, lang="vi") == 1.0
    assert exact_match("tp hcm", ["TP.HCM"], lang="vi") == 0.0  # dấu chấm bị bỏ -> "tphcm"
    assert exact_match("TPHCM", ["TP.HCM"], lang="vi") == 1.0
    assert exact_match("Paris", []) == 0.0
    assert f1_score("Paris", []) == 0.0


def test_compression_ratio_va_aggregate_bien():
    assert compression_ratio(100, 0) == 0.0
    assert compression_ratio(0, 500) == 0.0
    assert aggregate([]) == {"n": 0}
    # chế độ --no-reader: em/f1 là None
    agg = aggregate([{"em": None, "f1": None, "ratio": 0.2, "n_tokens_compressed": 100}])
    assert agg["n"] == 1 and agg["EM"] is None and agg["F1"] is None and agg["Ratio"] == pytest.approx(0.2)


def test_evidence_recall_bien():
    sample_no_gold = {"supporting_facts": [], "contexts": [{"title": "A", "sentences": ["x"], "is_supporting": False}]}
    assert evidence_recall(sample_no_gold, [(0, 0)]) is None
    sample_with_gold = {"supporting_facts": [["A", 0]], "contexts": [{"title": "A", "sentences": ["x"], "is_supporting": True}]}
    assert evidence_recall(sample_with_gold, []) == 0.0


def test_evaluate_script_markdown_csv_hops_and_plot(tmp_path):
    import json
    import subprocess
    import sys

    run_dir = tmp_path / "musique" / "itercomp"
    run_dir.mkdir(parents=True)
    rows = [
        {"id": "1", "hops": 2, "em": 1.0, "f1": 1.0, "ratio": 0.2, "n_tokens_compressed": 100,
         "evidence_recall": 1.0, "answer_in_context": 1.0, "n_llm_calls": 2, "iterations": 1, "latency_total": 1.5},
        {"id": "2", "hops": 3, "em": 0.0, "f1": 0.5, "ratio": 0.3, "n_tokens_compressed": 150,
         "evidence_recall": 0.5, "answer_in_context": 1.0, "n_llm_calls": 3, "iterations": 2, "latency_total": 2.5},
    ]
    (run_dir / "predictions.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    res = subprocess.run(
        [sys.executable, "scripts/evaluate.py", "--root", str(tmp_path), "--by-hops", "--plot"],
        capture_output=True, text=True, check=True,
    )
    assert "### musique" in res.stdout
    assert "2-hop (n)" in res.stdout and "3-hop (n)" in res.stdout
    assert (tmp_path / "summary.md").is_file()
    assert (tmp_path / "summary.csv").is_file()
    assert (tmp_path / "figs" / "f1_vs_ratio_musique.png").is_file()
