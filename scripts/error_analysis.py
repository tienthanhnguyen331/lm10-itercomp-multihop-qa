"""Xuất mẫu sai ra CSV để gán nhãn lỗi thủ công (taxonomy E1–E7 trong kế hoạch).  Owner: TV4.

  python scripts/error_analysis.py --pred outputs/musique/itercomp/predictions.jsonl --n 80 --annotator TV4
  python scripts/error_analysis.py --pred outputs/musique/itercomp/predictions.jsonl --n 80 --annotator TV2
Hai lệnh cùng seed nên ra cùng 80 mẫu, cùng thứ tự. TV4 gán dòng 1–50, TV2 gán dòng 31–80
-> 20 mẫu chồng (dòng 31–50) để tính độ đồng thuận bằng scripts/agreement.py.
Mở CSV bằng Excel/Google Sheets, điền cột error_code (E1..E7) và note. Cột auto_hint chỉ là gợi ý.
"""
import argparse
import csv
import os
import random

import _bootstrap  # noqa: F401

from lm10.utils import read_jsonl

TAXONOMY = {
    "E1": "Thiếu bằng chứng (câu vàng bị lọc mất)",
    "E2": "Dừng sớm (judge báo answerable khi chưa đủ)",
    "E3": "Câu hỏi phụ trôi / lặp",
    "E4": "Hết số vòng tối đa",
    "E5": "Reader suy luận sai dù đủ bằng chứng",
    "E6": "Lệch định dạng (đúng ý nhưng EM = 0)",
    "E7": "Nhãn dữ liệu sai / câu hỏi mơ hồ",
}


def hint(r, max_iter):
    h = []
    if r.get("evidence_recall") is not None and r["evidence_recall"] < 1:
        h.append("E1?")
    elif r.get("answer_in_context") == 0:
        h.append("E1?")
    if r.get("stop_reason") == "answerable" and (r.get("evidence_recall") or 1) < 1:
        h.append("E2?")
    if r.get("stop_reason") == "repeated_query":
        h.append("E3?")
    if r.get("iterations") and r["iterations"] >= max_iter and r.get("stop_reason") == "max_iter":
        h.append("E4?")
    ev = r.get("evidence_recall")
    has_evidence = ev == 1 if ev is not None else r.get("answer_in_context") == 1
    if has_evidence and (r.get("f1") or 0) < 0.5:
        h.append("E5?")
    if 0 < (r.get("f1") or 0) and not r.get("em"):
        h.append("E6?")
    return " ".join(h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-iter", type=int, default=5)
    ap.add_argument("--annotator", default="")
    ap.add_argument("--out")
    args = ap.parse_args()

    rows = [r for r in read_jsonl(args.pred) if r.get("em") == 0]
    random.Random(args.seed).shuffle(rows)
    rows = rows[: args.n]
    out = args.out or os.path.join(os.path.dirname(args.pred), f"errors_{args.annotator or 'sample'}.csv")
    with open(out, "w", encoding="utf-8-sig", newline="") as f:  # utf-8-sig để Excel đọc đúng tiếng Việt
        w = csv.writer(f)
        w.writerow(["id", "hops", "question", "gold", "pred", "f1", "evidence_recall", "answer_in_context",
                    "iterations", "stop_reason", "follow_ups", "compressed_context", "auto_hint",
                    "error_code", "note", "annotator"])
        for r in rows:
            follow = " | ".join(t.get("follow_up") or "" for t in (r.get("trace") or []) if t.get("follow_up"))
            w.writerow([r["id"], r.get("hops"), r["question"], " / ".join(r["answers"]), r["pred"],
                        round(r.get("f1") or 0, 3), r.get("evidence_recall"), r.get("answer_in_context"),
                        r.get("iterations"), r.get("stop_reason"), follow, (r.get("compressed_context") or "")[:1500],
                        hint(r, args.max_iter), "", "", args.annotator])
    print(f"Ghi {len(rows)} mẫu sai vào {out}")
    print("Taxonomy:", "; ".join(f"{k} = {v}" for k, v in TAXONOMY.items()))


if __name__ == "__main__":
    main()
