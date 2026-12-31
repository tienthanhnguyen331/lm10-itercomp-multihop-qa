"""In các số chẩn đoán dùng trong Results và Conclusion, để người đọc chéo đối chiếu.  Owner: TV1.

  python scripts/diagnose.py

Chỉ đọc outputs/, không ghi gì, chạy CPU.
  1. IterCOMP so với Raw, tách theo ngữ cảnh đủ hay thiếu bằng chứng vàng.
  2. LongLLMLingua so với LLMLingua-2: số đoạn văn còn giữ và tỉ lệ ngữ cảnh còn chứa đáp án.
  3. Judge của IterCOMP ở vòng 1, và mức tăng của IterCOMP+ đến từ nhóm câu nào.
  4. Khi judge nói đủ thì ngữ cảnh có đủ thật không, và IterCOMP+ còn kém Oracle bao nhiêu khi đã đủ bằng chứng.
"""
import os
import re

import _bootstrap  # noqa: F401
from significance import paired_bootstrap

from lm10.utils import read_jsonl

ENGLISH = ["musique", "2wiki", "hotpotqa"]


def load(dataset, method):
    return {r["id"]: r for r in read_jsonl(os.path.join("outputs", dataset, method, "predictions.jsonl"))}


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def diff(base, other, ids=None):
    """F1(other) − F1(base) theo điểm phần trăm, kèm KTC 95% và p (paired bootstrap)."""
    ids = list(base) if ids is None else ids
    r = paired_bootstrap({i: base[i]["f1"] for i in ids}, {i: other[i]["f1"] for i in ids})
    return f"{100 * r['diff']:+.2f} [{100 * r['lo']:+.2f}, {100 * r['hi']:+.2f}] p={r['p']:.4f}"


def split_by_evidence(runs):
    full = [i for i, r in runs.items() if r["evidence_recall"] == 1]
    missing = [i for i, r in runs.items() if r["evidence_recall"] < 1]
    return full, missing


def n_passages(run):
    return sum(1 for block in re.split(r"\n\s*\n", run["compressed_context"]) if block.strip())


def itercomp_vs_raw():
    print("1. IterCOMP − Raw (điểm F1)")
    for ds in ENGLISH:
        raw, base, plus = (load(ds, m) for m in ("raw", "itercomp", "itercomp_plus_v2"))
        full, missing = split_by_evidence(base)
        print(f"  {ds:<9} tất cả            {diff(raw, base)}")
        print(f"            đủ bằng chứng    {diff(raw, base, full)}  ({len(full) / len(base):.1%} số câu)")
        print(f"            thiếu bằng chứng {diff(raw, base, missing)}  ({len(missing) / len(base):.1%} số câu)")
        print(f"            IterCOMP+ − Raw  {diff(raw, plus)}; IterCOMP+ giữ đủ bằng chứng ở "
              f"{len(split_by_evidence(plus)[0]) / len(plus):.1%} số câu")


def long_vs_llmlingua2():
    print("\n2. LongLLMLingua − LLMLingua-2 (điểm F1)")
    for ds in ENGLISH:
        long, short = load(ds, "longllmlingua"), load(ds, "llmlingua2")
        needed = mean(n_passages(r) for r in load(ds, "oracle").values())  # Oracle chỉ giữ các đoạn vàng
        print(f"  {ds:<9} {diff(short, long)}; trung bình mỗi câu cần {needed:.2f} đoạn vàng")
        for name, runs in (("LongLLMLingua", long), ("LLMLingua-2", short)):
            print(f"            {name:<14} Ratio {mean(r['ratio'] for r in runs.values()):.3f}, "
                  f"còn {mean(n_passages(r) for r in runs.values()):.2f} đoạn, "
                  f"còn chứa đáp án {mean(bool(r['answer_in_context']) for r in runs.values()):.1%}")


def judge_and_gain():
    print("\n3. Judge của IterCOMP ở vòng 1 (ngữ cảnh vòng 1 chính là Single-pass) và nguồn của mức tăng")
    for ds in ENGLISH + ["vimqa"]:
        base, first, plus = (load(ds, m) for m in ("itercomp", "single_pass", "itercomp_plus_v2"))
        full, missing = split_by_evidence(first)
        accepted = {i for i, r in base.items() if r["stop_reason"] == "answerable" and len(r["trace"]) == 1}
        wrong = len(accepted.intersection(missing))
        print(f"  {ds:<9} đủ bằng chứng sau vòng 1: {len(full) / len(base):.1%}; khi thiếu, judge vẫn nói đủ "
              f"{wrong}/{len(missing)} = {wrong / len(missing):.1%}")
        total = sum(plus[i]["f1"] - base[i]["f1"] for i in base)
        for reason in ("answerable", "repeated_query"):
            ids = [i for i, r in base.items() if r["stop_reason"] == reason]
            share = sum(plus[i]["f1"] - base[i]["f1"] for i in ids) / total
            print(f"            IterCOMP dừng vì {reason:<14} ({len(ids) / len(base):.0%} số câu): "
                  f"IterCOMP+ − IterCOMP {diff(base, plus, ids)}, góp {share:.0%} mức tăng")


def accepted_and_oracle():
    print("\n4. Độ đúng của phán đoán \"đủ\", và IterCOMP+ so với Oracle khi đã đủ bằng chứng")
    for ds in ENGLISH + ["vimqa"]:
        base, plus, oracle = (load(ds, m) for m in ("itercomp", "itercomp_plus_v2", "oracle"))
        parts = []
        for name, runs in (("IterCOMP", base), ("IterCOMP+", plus)):
            accepted = [r for r in runs.values() if r["stop_reason"] == "answerable"]
            parts.append(f"{name} nói đủ {len(accepted)} câu, đủ thật {mean(r['evidence_recall'] == 1 for r in accepted):.0%}")
        gap = diff(oracle, plus, split_by_evidence(plus)[0])
        print(f"  {ds:<9} {'; '.join(parts)}; IterCOMP+ − Oracle {gap}")


if __name__ == "__main__":
    itercomp_vs_raw()
    long_vs_llmlingua2()
    judge_and_gain()
    accepted_and_oracle()
