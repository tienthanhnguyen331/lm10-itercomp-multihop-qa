import json

from lm10.data import load_dataset, sample_subset


def test_hotpot_format(tmp_path):
    raw = [{
        "_id": "h1", "question": "Q?", "answer": "A", "type": "bridge", "level": "hard",
        "supporting_facts": [["T1", 0], ["T2", 1]],
        "context": [["T1", ["s0 ", "s1"]], ["T2", ["x0", "x1"]], ["T3", ["d0"]]],
    }, {"_id": "h2", "question": "no answer in test split", "context": [], "supporting_facts": []}]
    p = tmp_path / "hotpot.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    out = load_dataset("hotpotqa", str(p))
    assert len(out) == 1
    s = out[0]
    assert s["contexts"][0]["sentences"] == ["s0", "s1"]
    assert [c["is_supporting"] for c in s["contexts"]] == [True, True, False]
    assert s["hops"] == 2 and s["lang"] == "en"


def test_2wiki_hops_from_titles(tmp_path):
    raw = [{"_id": "w1", "type": "bridge_comparison", "question": "Q?", "answer": "A",
            "supporting_facts": [["A", 0], ["B", 0], ["C", 0], ["D", 0]],
            "context": [[t, ["x."]] for t in "ABCDE"]}]
    p = tmp_path / "dev.json"
    p.write_text(json.dumps(raw), encoding="utf-8")
    assert load_dataset("2wiki", str(p))[0]["hops"] == 4


def test_musique_format(tmp_path):
    ex = {"id": "3hop1__1_2_3", "question": "Q?", "answer": "A", "answer_aliases": ["A1"], "answerable": True,
          "question_decomposition": [{}, {}, {}],
          "paragraphs": [{"idx": 0, "title": "P0", "paragraph_text": "First sentence. Second one here.", "is_supporting": True},
                         {"idx": 1, "title": "P1", "paragraph_text": "Noise.", "is_supporting": False}]}
    p = tmp_path / "musique.jsonl"
    p.write_text(json.dumps(ex) + "\n", encoding="utf-8")
    s = load_dataset("musique", str(p))[0]
    assert s["hops"] == 3
    assert s["answers"] == ["A", "A1"]
    assert s["contexts"][0]["sentences"] == ["First sentence.", "Second one here."]
    assert s["supporting_facts"] == [] and s["contexts"][0]["is_supporting"]


def test_vimqa_is_vietnamese(tmp_path):
    raw = [{"_id": "v1", "question": "Câu hỏi?", "answer": "Hà Nội", "supporting_facts": [["T", 0]],
            "context": [["T", ["Câu một."]]]}]
    p = tmp_path / "vimqa.json"
    p.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
    s = load_dataset("vimqa", str(p))[0]
    assert s["lang"] == "vi" and s["dataset"] == "vimqa"


def test_subset_is_deterministic():
    xs = [{"id": str(i)} for i in range(100)]
    a = sample_subset(xs, 10, seed=42)
    b = sample_subset(xs, 10, seed=42)
    assert a == b and len(a) == 10
    assert [int(x["id"]) for x in a] == sorted(int(x["id"]) for x in a)


def test_hf_column_format(tmp_path):
    """Định dạng cột của Hugging Face (ví dụ nguyenlab/vimqa sau khi to_json)."""
    row = {"id": "u1", "question": "Hà Nội là thủ đô của Việt Nam phải không?", "answer": "đúng", "type": "bridge",
           "context": {"title": ["Hà Nội", "Huế"], "sentences": [["Hà Nội là thủ đô.", "Câu 2."], ["Huế là cố đô."]]},
           "supporting_facts": {"title": ["Hà Nội"], "sent_id": [0]}}
    p = tmp_path / "vimqa_hf.jsonl"
    p.write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
    s = load_dataset("vimqa", str(p))[0]
    assert [c["title"] for c in s["contexts"]] == ["Hà Nội", "Huế"]
    assert s["supporting_facts"] == [["Hà Nội", 0]]
    assert [c["is_supporting"] for c in s["contexts"]] == [True, False]
    assert s["answers"] == ["đúng"] and s["lang"] == "vi"
