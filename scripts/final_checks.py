"""Áp dụng máy móc các luật đọc kết quả đã chốt ở D27 (docs/decisions.md).  Owner: TV1.

  python scripts/final_checks.py            # in ra màn hình, phần nào chưa có kết quả thì ghi "chưa có"
  python scripts/final_checks.py --write    # ghi thêm outputs/final_checks.md

Mọi chênh lệch là F1 theo điểm phần trăm, paired bootstrap 10.000 lần, seed 42. "Có" nghĩa là KTC 95% không chứa 0.
Chạy CPU, không gọi LLM.
"""
import argparse
import csv
import os

import _bootstrap  # noqa: F401
from diagnose import ENGLISH, n_passages
from significance import paired_bootstrap

from lm10.utils import read_jsonl

OLD_VIMQA_IDS = "data/processed/vimqa_dev300.ids.txt"


class Runs:
    """Đọc kết quả theo (bộ, phương pháp), trả None nếu chưa chạy."""

    def __init__(self, root):
        self.root, self.cache = root, {}

    def get(self, ds, method):
        if (ds, method) not in self.cache:
            path = os.path.join(self.root, ds, method, "predictions.jsonl")
            rows = {r["id"]: r for r in read_jsonl(path)} if os.path.exists(path) else None
            self.cache[(ds, method)] = rows if rows and all(r.get("f1") is not None for r in rows.values()) else None
        return self.cache[(ds, method)]

    def diff(self, ds, base, other, ids=None):
        a, b = self.get(ds, base), self.get(ds, other)
        if a is None or b is None:
            return None
        ids = [i for i in (a if ids is None else ids) if i in a and i in b]
        if not ids:
            return None
        return paired_bootstrap({i: 100 * a[i]["f1"] for i in ids}, {i: 100 * b[i]["f1"] for i in ids})


def show(r):
    if r is None:
        return "chưa có"
    return f"{r['diff']:+.2f} [{r['lo']:+.2f}, {r['hi']:+.2f}], p = {r['p']:.4f}, n = {r['n']}"


def better(r):
    return r is not None and r["lo"] > 0


def score(runs, ds, method):
    rows = runs.get(ds, method)
    if rows is None:
        return "chưa có"
    f1, ratio = (sum(r[k] for r in rows.values()) / len(rows) for k in ("f1", "ratio"))
    return f"F1 {100 * f1:.2f}, Ratio {ratio:.3f}"


def part_a(runs, out):
    out.append("## A. ViMQA đủ split validation")
    base, plus, oracle = (runs.get("vimqa", m) for m in ("itercomp", "itercomp_plus_v2", "oracle"))
    if not (base and plus and oracle):
        out.append("chưa có đủ itercomp, itercomp_plus_v2, oracle")
        return
    with open(OLD_VIMQA_IDS, encoding="utf-8") as f:
        old = {line.strip() for line in f if line.strip()}
    ids = [i for i in base if i in plus and i in oracle]
    multi = {i for i in ids if n_passages(oracle[i]) >= 2}  # Oracle chỉ giữ các đoạn vàng
    new = [i for i in ids if i not in old]
    out.append(f"{len(ids)} câu: {len(multi)} câu cần từ hai đoạn văn, {len(ids) - len(multi)} câu chỉ cần một đoạn; "
               f"{len(new)} câu mới chưa dùng trước 31/12")
    pair = ("vimqa", "itercomp", "itercomp_plus_v2")
    a1 = runs.diff(*pair, [i for i in new if i in multi])
    a2 = runs.diff(*pair, [i for i in new if i not in multi])
    out.append(f"- A1 (chính, câu MỚI cần hai đoạn) IterCOMP+ − IterCOMP: {show(a1)} -> "
               + ("chưa có câu mới" if a1 is None else "XÁC NHẬN" if better(a1) else "KHÔNG xác nhận được"))
    out.append(f"- A2 (câu MỚI một đoạn) IterCOMP+ − IterCOMP: {show(a2)} -> "
               + ("chưa có câu mới" if a2 is None else "thêm vòng có hại" if a2["hi"] < 0 else
                  "có lợi" if better(a2) else "chưa thấy khác biệt"))
    out.append(f"- A3 toàn bộ: IterCOMP+ − IterCOMP {show(runs.diff(*pair))}")
    out.append(f"  toàn bộ: IterCOMP+ − Raw {show(runs.diff('vimqa', 'raw', 'itercomp_plus_v2'))}")
    out.append(f"  câu hai đoạn, cả cũ và mới: IterCOMP+ − IterCOMP {show(runs.diff(*pair, sorted(multi)))}; "
               f"IterCOMP+ − Raw {show(runs.diff('vimqa', 'raw', 'itercomp_plus_v2', sorted(multi)))}")
    a4 = runs.diff("vimqa", "abl_k85", "itercomp_plus_v2")
    out.append(f"- A4 cùng mức token: IterCOMP+ ({score(runs, 'vimqa', 'itercomp_plus_v2')}) − IterCOMP k = 85 "
               f"({score(runs, 'vimqa', 'abl_k85')}): {show(a4)} -> "
               + ("chưa có" if a4 is None else "không chỉ do nhiều token hơn" if better(a4) else "chưa loại trừ được là do token"))
    out.append(f"- A5 bỏ phán đoán: {show(runs.diff('vimqa', 'itercomp', 'itercomp_no_judge_nohistory'))}; "
               f"cho xem câu hỏi cũ: {show(runs.diff('vimqa', 'itercomp', 'itercomp_history'))}; "
               f"cả hai: {show(runs.diff('vimqa', 'itercomp', 'itercomp_no_judge'))}")


def part_b(runs, out):
    out.append("\n## B. Cách cài lại IterCOMP có làm đổi kết luận không")
    variants = ["itercomp", "itercomp_raw_scores", "itercomp_literal"]
    for ds in ENGLISH:
        out.append(f"- {ds}: " + "; ".join(f"{v} {score(runs, ds, v)}" for v in variants))
        diffs = {v: runs.diff(ds, v, "itercomp_plus_v2") for v in variants}
        for v, r in diffs.items():
            out.append(f"    IterCOMP+ − {v}: {show(r)}")
        ready = all(diffs.values())
        out.append("    -> " + ("chưa có đủ" if not ready else "IterCOMP+ hơn mọi cách cài" if all(map(better, diffs.values()))
                                else "có cách cài mà IterCOMP+ KHÔNG hơn có ý nghĩa, phải viết rõ trong bài"))
        same = runs.diff(ds, "itercomp_raw_scores", "itercomp_plus_v2_raw_scores")
        out.append(f"    cùng bỏ chuẩn hoá: IterCOMP+ − IterCOMP {show(same)}")


def part_c(runs, out):
    out.append("\n## C. Lặp nhiều vòng có hơn lọc một lần ở cùng mức token không")
    for ds in ENGLISH + ["vimqa"]:
        r = runs.diff(ds, "single_pass_matched", "itercomp_plus_v2")
        out.append(f"- {ds}: Single-pass {score(runs, ds, 'single_pass_matched')}; IterCOMP+ {score(runs, ds, 'itercomp_plus_v2')}; "
                   f"chênh {show(r)} -> " + ("chưa có" if r is None else "có" if better(r) else "chưa chứng minh được"))


    for ds in ENGLISH:  # tuỳ chọn, chỉ in khi đã chạy
        r = runs.diff(ds, "longllmlingua_matched", "itercomp_plus_v2")
        if r is not None:
            out.append(f"- {ds}: IterCOMP+ − LongLLMLingua cùng mức token ({score(runs, ds, 'longllmlingua_matched')}): {show(r)}")


def part_d(root, out):
    out.append("\n## D. Tổng token đầu vào LLM phải đọc (judge + reader), so với Raw")
    for ds in ENGLISH + ["vimqa"]:
        path = os.path.join(root, f"cost_{ds}.csv")
        if not os.path.exists(path):
            out.append(f"- {ds}: chưa có")
            continue
        with open(path, encoding="utf-8") as f:
            rows = {r["method"]: r for r in csv.DictReader(f)}
        out.append(f"- {ds}: " + "; ".join(f"{m} {rows[m]['vs_raw']} lần ({rows[m]['llm_calls']} lần gọi)"
                                           for m in ("itercomp", "itercomp_plus_v2", "itercomp_no_judge") if m in rows)
                   + f" [{next(iter(rows.values()))['tokenizer']}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    runs, out = Runs(args.root), ["# Kết quả các lượt kiểm tra cuối, đọc theo luật D27", ""]
    part_a(runs, out)
    part_b(runs, out)
    part_c(runs, out)
    part_d(args.root, out)
    text = "\n".join(out)
    print(text)
    if args.write:
        with open(os.path.join(args.root, "final_checks.md"), "w", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
