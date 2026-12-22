"""Bảng tổng hợp thang cải tiến IterCOMP+ v2 trên tập tinh chỉnh (D19, luật chọn theo D20).  Owner: TV1.

  python scripts/tune_report.py                 # đọc outputs/tune/<dataset>/<tag>/, in ra màn hình, ghi outputs/tune/REPORT.md

Luật chọn (D20, chốt TRƯỚC khi có kết quả tinh chỉnh):
  1. Mốc so sánh là IterCOMP ở CÙNG mức token: F1 tốt nhất mà IterCOMP (k = 90, 85, 80) đạt được với không quá số token của
     bậc đang xét, nội suy tuyến tính theo Ratio giữa hai đối chứng kề nhau.
  2. Mức hơn = F1 của bậc - F1 của mốc, trung bình hai bộ. Bậc tốn nhiều token hơn cả k = 80 ở một bộ thì loại.
  3. Lấy bậc có mức hơn cao nhất; hoà (chênh < 0.5 F1) thì lấy bậc có ít thành phần hơn.
  4. Chỉ gọi bậc đó là IterCOMP+ v2 nếu mức hơn >= 1.0 F1. Không thì báo cáo IterCOMP+ v1 như kết quả âm kèm phân tích.
"""
import argparse
import os
from collections import Counter

import _bootstrap  # noqa: F401

from lm10.utils import read_jsonl
from significance import load, paired_bootstrap

DATASETS = ["musique", "hotpotqa"]
CONTROLS = ["itercomp", "itercomp_k85", "itercomp_k80"]  # đường F1 - Ratio của IterCOMP
# (tag, mô tả, số thành phần cộng thêm; None = đối chứng, không phải ứng viên)
LADDER = [
    ("itercomp", "IterCOMP, k=90 (cấu hình bài báo)", None),
    ("itercomp_k85", "IterCOMP, k=85", None),
    ("itercomp_k80", "IterCOMP, k=80", None),
    ("plus_S", "+S judge nghiêm ngặt", 1),
    ("plus_SJ", "+J judge thấy câu hỏi phụ đã hỏi", 2),
    ("plus_SJT", "+T judge thấy tiêu đề đoạn chưa lấy", 3),
    ("plus_SJTV", "+V vòng >=2 chỉ lấy câu mới", 4),
]
MIN_GAIN, TIE = 1.0, 0.5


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


def budget_f1(points, ratio):
    """F1 tốt nhất IterCOMP đạt được với KHÔNG QUÁ `ratio` token. points = [(Ratio, F1)] của các đối chứng.

    Nội suy tuyến tính giữa hai đối chứng kề nhau; đối chứng rẻ hơn mà F1 cao hơn thì lấy đối chứng đó.
    Ít token hơn cả đối chứng rẻ nhất: so với đối chứng rẻ nhất. Nhiều token hơn mọi đối chứng: None (không có mốc).
    """
    pts = sorted(points)
    if ratio > pts[-1][0]:
        return None
    if ratio <= pts[0][0]:
        return pts[0][1]
    best = max(f for r, f in pts if r <= ratio)
    for (r0, f0), (r1, f1) in zip(pts, pts[1:]):
        if r0 <= ratio <= r1 and r1 > r0:
            best = max(best, f0 + (f1 - f0) * (ratio - r0) / (r1 - r0))
    return best


def matched_gain(results, tag):
    """{bộ: F1 của `tag` - F1 của IterCOMP ở cùng mức token}; None nếu thiếu đối chứng hoặc vượt dải token của đối chứng."""
    out = {}
    for ds in DATASETS:
        ref = None
        if ds in results.get(tag, {}) and all(ds in results.get(c, {}) for c in CONTROLS):
            ref = budget_f1([(results[c][ds]["Ratio"], results[c][ds]["F1"]) for c in CONTROLS], results[tag][ds]["Ratio"])
        out[ds] = None if ref is None else results[tag][ds]["F1"] - ref
    return out


def decide(results):
    """Áp luật D20. Trả về (tag được chọn hoặc None, đạt/không/chưa kết luận, dòng giải thích)."""
    missing = [c for c in CONTROLS if any(ds not in results.get(c, {}) for ds in DATASETS)]
    if missing:
        return None, None, f"Còn thiếu đối chứng {', '.join(missing)} nên chưa áp được luật chọn."
    comps = {t: k for t, _, k in LADDER if k}
    done = [t for t in comps if all(ds in results.get(t, {}) for ds in DATASETS)]
    todo = [t for t in comps if t not in done]
    gains = {t: matched_gain(results, t) for t in done}
    ok = {t: mean(g.values()) for t, g in gains.items() if all(v is not None for v in g.values())}
    note = f" Tạm thời, còn thiếu bậc: {', '.join(todo)}." if todo else ""
    if not ok:
        return None, (None if todo else False), "Chưa có bậc nào nằm trong dải token của đối chứng (k = 90 đến 80)." + note
    top = max(ok.values())
    best = min((t for t in ok if top - ok[t] < TIE), key=lambda t: comps[t])
    per = ", ".join(f"{ds} {gains[best][ds]:+.2f}" for ds in DATASETS)
    msg = f"Bậc được chọn theo luật: `{best}`, hơn IterCOMP ở cùng mức token {ok[best]:+.2f} F1 (trung bình hai bộ; {per})." + note
    return best, (None if todo else ok[best] >= MIN_GAIN), msg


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

    # lượt chạy dở (ít câu hơn lượt đầy đủ nhất của cùng bộ) thì không đem so
    partial = []
    for ds in DATASETS:
        full = max((r[ds]["n"] for r in results.values() if ds in r), default=0)
        for tag in list(results):
            if ds in results[tag] and results[tag][ds]["n"] < full:
                partial.append(f"{tag}/{ds} ({results[tag][ds]['n']}/{full} câu)")
                del results[tag][ds], rows_by[(tag, ds)]

    L = ["# Thang IterCOMP+ v2 trên tập tinh chỉnh (D19, luật chọn D20)", ""]
    if partial:
        L += ["Bỏ qua lượt chạy dở: " + ", ".join(partial) + ". Chạy lại đúng lệnh để chạy tiếp phần còn thiếu.", ""]
    L += ["## Theo từng bộ", "",
         "| Bậc | Bộ | n | F1 | ΔF1 so với IterCOMP k=90 [KTC 95%] | EM | Ratio | Recall | AIC | Vòng | Gọi LLM | Dừng: answerable / repeated / max_iter / lỗi (parse, no_follow_up) |",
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

    L += ["", "## So với IterCOMP ở cùng mức token", "",
          "| Bậc | F1 MuSiQue | F1 HotpotQA | F1 TB | Ratio MuSiQue | Ratio HotpotQA | Hơn: MuSiQue | Hơn: HotpotQA | Hơn: TB |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for tag, desc, comp in LADDER:
        r = results.get(tag, {})
        if not all(ds in r for ds in DATASETS):
            continue
        cells = ["–"] * 3
        if comp:
            g = matched_gain(results, tag)
            vals = [g[ds] for ds in DATASETS]
            cells = ["chưa có mốc" if v is None else f"{v:+.2f}" for v in vals]
            cells.append("–" if None in vals else f"{mean(vals):+.2f}")
        L.append(f"| {desc} | {r['musique']['F1']:.2f} | {r['hotpotqa']['F1']:.2f} | {mean(r[ds]['F1'] for ds in DATASETS):.2f} "
                 f"| {r['musique']['Ratio']:.3f} | {r['hotpotqa']['Ratio']:.3f} | {' | '.join(cells)} |")

    best, passed, msg = decide(results)
    verdict = {True: "ĐẠT — chạy bậc này một lần trên 3 tập 500 câu.", False: "KHÔNG ĐẠT — báo cáo v1 như kết quả âm kèm phân tích.",
               None: "Chưa kết luận."}[passed]
    L += ["", "## Kết luận theo luật D20", "", msg, "", f"**{verdict}**", ""]
    text = "\n".join(L)
    print(text)
    out = args.out or os.path.join(args.root, "REPORT.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nĐã ghi {out}")


if __name__ == "__main__":
    main()
