"""Test bổ sung cho độ đo (S1.18).  Owner: TV4.

Mỗi test ghi lại hành vi HIỆN TẠI của src/lm10/metrics.py cho các ca dễ gây tranh cãi,
để báo cáo nói rõ cách chấm điểm và để không ai vô tình đổi độ đo giữa chừng.
"""
import unicodedata

import pytest

from lm10.metrics import answer_in_context, exact_match, f1_score, normalize_answer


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
