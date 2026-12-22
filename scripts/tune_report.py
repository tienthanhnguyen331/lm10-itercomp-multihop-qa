"""Bảng tổng hợp thang cải tiến IterCOMP+ v2 trên tập tinh chỉnh (D19).  Owner: TV1.

  python scripts/tune_report.py                 # đọc outputs/tune/<dataset>/<tag>/, in ra màn hình, ghi outputs/tune/REPORT.md

Luật chọn (cố định TRƯỚC khi chạy, xem docs/decisions.md D19):
  1. Chỉ xét các bậc có Ratio <= 1.35 x Ratio của IterCOMP gốc ở CẢ HAI bộ.
  2. Trong số đó lấy bậc có F1 trung bình hai bộ cao nhất; hoà (chênh < 0.5 F1) thì lấy bậc có ít thành phần hơn.
  3. Chỉ gọi bậc đó là IterCOMP+ v2 nếu F1 trung bình hơn CẢ IterCOMP gốc LẪN IterCOMP k=85 (đối chứng ngân sách token) >= 1.0.
     Không thoả thì kết luận âm: báo cáo IterCOMP+ v1 như kết quả âm kèm phân tích.
"""
import argparse
import os
from collections import Counter

import _bootstrap  # noqa: F401

from lm10.utils import read_jsonl
from significance import load, paired_bootstrap

DATASETS = ["musique", "hotpotqa"]
# (tag, mô tả, số thành phần cộng thêm; None = đối chứng, không phải ứng viên)
LADDER = [
    ("itercomp", "IterCOMP (cấu hình bài báo)", 0),
    ("itercomp_k85", "IterCOMP, k=85 (đối chứng ngân sách token)", None),
    ("plus_S", "+S judge nghiêm ngặt", 1),
    ("plus_SJ", "+J judge thấy câu hỏi phụ đã hỏi", 2),
    ("plus_SJT", "+T judge thấy tiêu đề đoạn chưa lấy", 3),
    ("plus_SJTV", "+V vòng >=2 chỉ lấy câu mới", 4),
    ("plus_SJTVN", "+N thêm câu lân cận ±1", 5),
]
RATIO_CAP, MIN_GAIN, TIE = 1.35, 1.0, 0.5


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else float("nan")


def stats(rows):
    return {
        "n": len(rows), "F1": 100 * mean(r["f1"] for r in rows), "EM": 100 * mean(r["em"] for r in rows),
        "Ratio": mean(r["ratio"] for r in rows), "recall": mean(r.get("evidence_recall") for r in rows),
        "aic": mean(r.get("answer_in_context") for r in rows), "rounds": mean(r.get("iterations") for r in rows),
        "calls": mean(r.get("n_llm_calls") for r in rows), "stops": Counter(r.get("stop_reason") for r in rows),
    }


def decide(results):
    """Áp luật D19. Trả về (tag được chọn hoặc None, đạt/không/chưa kết luận, dòng giải thích)."""
    base = results.get("itercomp", {})
    if any(ds not in base for ds in DATASETS):
        return None, None, "Chưa có IterCOMP gốc ở cả hai bộ nên chưa áp được luật chọn."
    comps = {t: k for t, _, k in LADDER if k}
    macro = lambda t: mean(results[t][ds]["F1"] for ds in DATASETS)  # noqa: E731
    cands = [t for t in comps if all(ds in results.get(t, {}) for ds in DATASETS)]
    ok = [t for t in cands if all(results[t][ds]["Ratio"] <= RATIO_CAP * base[ds]["Ratio"] for ds in DATASETS)]
    if not ok:
        return None, False, f"Không bậc nào thoả Ratio <= {RATIO_CAP} x IterCOMP ở cả hai bộ (hoặc chưa chạy bậc nào)."
    top = max(ok, key=macro)
    best = min((t for t in ok if macro(top) - macro(t) < TIE), key=lambda t: comps[t])
    g0 = macro(best) - macro("itercomp")
    has85 = all(ds in results.get("itercomp_k85", {}) for ds in DATASETS)
    g85 = macro(best) - macro("itercomp_k85") if has85 else None
    msg = f"Bậc được chọn theo luật: `{best}` (F1 TB {macro(best):.2f}); hơn IterCOMP gốc {g0:+.2f}"
    msg += f", hơn IterCOMP k=85 {g85:+.2f}." if has85 else "; CHƯA có đối chứng k=85 nên chưa kết luận."
    if not has85:
        return best, None, msg
    return best, (g0 >= MIN_GAIN and g85 >= MIN_GAIN), msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs/tune")
    ap.add_argument("--out", default=None, help="mặc định <root>/REPORT.md")
    ap.add_argument("--n-boot", type=int, default=2000)
    args = ap.parse_args()

    results, rows_by = {}, {}
    for tag, _, _ in LADDER:
        for ds in DATASETS:
            p = os.path.join(args.root, ds, tag)
            if os.path.exists(os.path.join(p, "predictions.jsonl")):
                rows = read_jsonl(os.path.join(p, "predictions.jsonl"))
                if rows:
                    results.setdefault(tag, {})[ds] = stats(rows)
                    rows_by[(tag, ds)] = p
    if not results:
        raise SystemExit(f"Chưa có kết quả nào trong {args.root}/<dataset>/<tag>/")

    L = ["# Thang IterCOMP+ v2 trên tập tinh chỉnh (D19)", "", "## Theo từng bộ", "",
         "| Bậc | Bộ | n | F1 | ΔF1 so với IterCOMP [KTC 95%] | EM | Ratio | Recall | AIC | Vòng | Gọi LLM | Dừng: answerable / repeated / max_iter / lỗi (parse, no_follow_up) |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for tag, desc, _ in LADDER:
        for ds in DATASETS:
            s = results.get(tag, {}).get(ds)
            if not s:
                continue
            delta = "–"
            if tag != "itercomp" and ("itercomp", ds) in rows_by:
                r = paired_bootstrap(load(rows_by[("itercomp", ds)], "f1"), load(rows_by[(tag, ds)], "f1"), args.n_boot)
                if r:
                    delta = f"{100 * r['diff']:+.2f} [{100 * r['lo']:+.2f}, {100 * r['hi']:+.2f}]"
            st = s["stops"]
            err = s["n"] - st.get("answerable", 0) - st.get("repeated_query", 0) - st.get("max_iter", 0)
            L.append(f"| {desc} | {ds} | {s['n']} | {s['F1']:.2f} | {delta} | {s['EM']:.2f} | {s['Ratio']:.3f} | {s['recall']:.3f} "
                     f"| {s['aic']:.3f} | {s['rounds']:.2f} | {s['calls']:.2f} | {st.get('answerable', 0)} / {st.get('repeated_query', 0)} / {st.get('max_iter', 0)} / {err} |")

    L += ["", "## Trung bình hai bộ + luật chọn", "",
          "| Bậc | F1 MuSiQue | F1 HotpotQA | F1 TB | Ratio MuSiQue | Ratio HotpotQA | Thoả Ratio ≤ 1.35× IterCOMP? |", "| --- | --- | --- | --- | --- | --- | --- |"]
    base = results.get("itercomp", {})
    for tag, desc, _ in LADDER:
        r = results.get(tag, {})
        if not all(ds in r for ds in DATASETS):
            continue
        ok = "–" if tag == "itercomp" or any(ds not in base for ds in DATASETS) else (
            "có" if all(r[ds]["Ratio"] <= RATIO_CAP * base[ds]["Ratio"] for ds in DATASETS) else "KHÔNG")
        L.append(f"| {desc} | {r['musique']['F1']:.2f} | {r['hotpotqa']['F1']:.2f} | {mean(r[ds]['F1'] for ds in DATASETS):.2f} "
                 f"| {r['musique']['Ratio']:.3f} | {r['hotpotqa']['Ratio']:.3f} | {ok} |")

    best, passed, msg = decide(results)
    verdict = {True: "ĐẠT — chạy bậc này một lần trên 3 tập 500 câu.", False: "KHÔNG ĐẠT — báo cáo v1 như kết quả âm kèm phân tích.",
               None: "Chưa kết luận."}[passed]
    L += ["", "## Kết luận theo luật D19", "", msg, "", f"**{verdict}**", ""]
    text = "\n".join(L)
    print(text)
    out = args.out or os.path.join(args.root, "REPORT.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nĐã ghi {out}")


if __name__ == "__main__":
    main()
