import unicodedata

import pytest

from lm10.metrics import (aggregate, answer_in_context, evidence_recall, exact_match, f1_score,
                          normalize_answer)
from lm10.utils import percentile, read_jsonl


@pytest.fixture
def bridge():
    return read_jsonl("tests/fixtures/tiny.jsonl")[0]


def test_normalize_en():
    assert normalize_answer("The Eiffel Tower!") == "eiffel tower"


def test_em_ignores_article_and_case():
    assert exact_match("the croatia", ["Croatia"]) == 1.0
    assert exact_match("Serbia", ["Croatia"]) == 0.0


def test_f1_partial():
    assert f1_score("Hart Institute", ["Hart Institute of Technology"]) == pytest.approx(2 / 3)


def test_f1_max_over_aliases():
    assert f1_score("Blue Fork", ["the Blue Fork", "Blue Fork River"]) == 1.0


def test_yes_no_rule():
    assert f1_score("yes", ["no"]) == 0.0
    assert f1_score("yes it is", ["yes"]) == 0.0


def test_vietnamese_nfc_and_punctuation():
    decomposed = unicodedata.normalize("NFD", "Nghệ An.")
    assert exact_match(decomposed, ["Nghệ An"], lang="vi") == 1.0
    # tiếng Việt không bỏ "a/an/the"
    assert normalize_answer("An Giang", "vi") == "an giang"


def test_evidence_recall_sentence_level(bridge):
    # gold = (Silver Harbor, 0) và (Anna Kovac, 1) -> doc_idx 1 và 3
    assert evidence_recall(bridge, [(1, 0)]) == 0.5
    assert evidence_recall(bridge, [(1, 0), (3, 1), (0, 0)]) == 1.0
    assert evidence_recall(bridge, None) is None


def test_evidence_recall_paragraph_level(bridge):
    bridge = dict(bridge, supporting_facts=[])  # giống MuSiQue: chỉ có is_supporting
    assert evidence_recall(bridge, [(3, 0)]) == 0.5


def test_answer_in_context():
    assert answer_in_context(["Croatia"], "She was born in Zagreb, Croatia.") == 1.0
    assert answer_in_context(["Croatia"], "She was born in Zagreb.") == 0.0


def test_percentile_matches_numpy():
    np = pytest.importorskip("numpy")
    xs = [0.1, 0.5, 0.2, 0.9, 0.7, 0.3, 0.8]
    for q in (50, 85, 90, 95):
        assert percentile(xs, q) == pytest.approx(float(np.percentile(xs, q)))


def test_aggregate_scale():
    agg = aggregate([{"em": 1.0, "f1": 1.0, "ratio": 0.2}, {"em": 0.0, "f1": 0.5, "ratio": 0.4}])
    assert agg["EM"] == 50 and agg["F1"] == 75 and agg["Ratio"] == pytest.approx(0.3)


def test_vimqa_yes_no():
    assert exact_match("Đúng.", ["đúng"], lang="vi") == 1.0
    assert f1_score("đúng", ["không"], lang="vi") == 0.0
