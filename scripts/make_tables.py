"""Sinh bảng LaTeX cho báo cáo từ outputs/<dataset>/<method>/predictions.jsonl.  Owner: TV4.

  python scripts/make_tables.py                       # ghi outputs/tables/{data,main_all,controls,cost,ablation,hops}.tex
  cp outputs/tables/*.tex report/tables/              # bảng sinh ra đúng như trong bài, chép đè được

- main_all: bốn bộ dữ liệu, mỗi bộ 3 cột EM / F1 / Ratio. Dòng "same budget" là phương pháp nới ngưỡng k để giữ ít nhất
  bằng số token của IterCOMP+ (D22, D27).  † = F1 khác --base có ý nghĩa (paired bootstrap, KTC 95% không chứa 0).
  In đậm F1 cao nhất, không tính Oracle vì Oracle dùng bằng chứng vàng.
- controls: F1 của 2x2 phán đoán x lịch sử (D26).   - cost: tổng token judge + reader đọc so với Raw (outputs/cost_<bộ>.csv).
- data: quy mô dữ liệu, số token đếm bằng tokenizer của reader.   - ablation: MuSiQue, từng cấu hình so với IterCOMP.   - hops: F1 theo số bước; ViMQA tính theo số đoạn văn vàng.
Cần \\usepackage{booktabs} và lệnh \\itercompplus trong main.tex. Thiếu kết quả nào thì ô đó in "–".
"""
import argparse
import csv
import os

import _bootstrap  # noqa: F401
from significance import load, paired_bootstrap

from lm10.metrics import aggregate
from lm10.utils import read_jsonl

PLUS = r"\itercompplus{}"
NAMES = {
    "oracle": "Oracle", "raw": "Raw", "single_pass": "Single-pass", "selective_context": "Selective-Context",
    "llmlingua2": "LLMLingua-2", "longllmlingua": "LongLLMLingua", "itercomp": "IterCOMP",
    "itercomp_plus_v2": PLUS + " (ours)",
}
SAME = r"\quad same budget"
# mỗi dòng: (tên in ra, thư mục kết quả hoặc {bộ: thư mục} khi mỗi bộ cần ngưỡng khác nhau)
ROWS = [
    (NAMES["oracle"], "oracle"), (NAMES["raw"], "raw"),
    (NAMES["single_pass"], "single_pass"), (SAME, "single_pass_matched"),
    (NAMES["selective_context"], "selective_context"), (NAMES["llmlingua2"], "llmlingua2"), (NAMES["longllmlingua"], "longllmlingua"),
    (NAMES["itercomp"], "itercomp"),
    (SAME, {"musique": "abl_k85", "2wiki": "abl_k65", "hotpotqa": "abl_k80", "vimqa": "abl_k85"}),
    (NAMES["itercomp_plus_v2"], "itercomp_plus_v2"),
]
DS_NAMES = {"musique": "MuSiQue", "2wiki": "2Wiki", "hotpotqa": "HotpotQA", "vimqa": "ViMQA"}
CONTROLS = [("yes", "no", "itercomp"), ("yes", "yes", "itercomp_history"), ("no", "no", "itercomp_no_judge_nohistory"),
            ("no", "yes", "itercomp_no_judge"), (None, None, "itercomp_plus_v2")]
ABLATION = [
    ("itercomp", "IterCOMP (base)"),
    ("abl_sem_only", r"Only $S_{sem}$ ($\lambda$=1)"),
    ("abl_lex_only", r"Only $S_{lex}$ ($\lambda$=0)"),
    ("itercomp_raw_scores", "No min--max normalization"),                     # D27
    ("itercomp_literal", r"No min--max, no titles, $\geq P_k$"),              # D27: đúng từng chữ của bài báo
    ("abl_k80", r"$k$=80"),
    ("abl_k85", r"$k$=85"),
    ("abl_k95", r"$k$=95"),
    ("abl_iter1", r"$T$=1"),
    ("abl_iter2", r"$T$=2"),
    ("abl_iter3", r"$T$=3"),
    ("single_pass", r"Single-pass ($k$=90)"),
    ("single_pass_matched", r"Single-pass ($k$=80)"),                         # D27: cùng mức token với IterCOMP+
    ("itercomp_no_judge", "No verdict + history"),
    ("itercomp_plus_neighbors_only", r"+ neighbor sentences ($\pm$1)"),   # v1 (D21): kết quả âm
    ("itercomp_plus_concat_only", "+ question in every query"),
    ("itercomp_plus", "+ both"),
    ("itercomp_plus_v2", PLUS),
]
COST = [("raw", "Raw"), ("single_pass", "Single-pass"), ("llmlingua2", "LLMLingua-2"), ("longllmlingua", "LongLLMLingua"),
        ("itercomp", "IterCOMP"), ("itercomp_history", "+ history"), ("itercomp_no_judge_nohistory", "no verdict"),
        ("itercomp_no_judge", "no verdict + history"), ("itercomp_plus_v2", PLUS)]
HOPS = [("musique", (2, 3, 4)), ("2wiki", (2, 4)), ("vimqa", (1, 2))]
DATA = [("musique", "En", 2417, 20), ("2wiki", "En", 12576, 10), ("hotpotqa", "En", 7405, 10), ("vimqa", "Vi", 1003, 10)]  # số câu của cả tập, số đoạn/câu


def run_dir(root, ds, m):
    return os.path.join(root, ds, m)


def has(root, ds, m):
    return bool(m) and os.path.exists(os.path.join(run_dir(root, ds, m), "predictions.jsonl"))


def stats(root, ds, m):
    if not has(root, ds, m):
        return None
    agg = aggregate(read_jsonl(os.path.join(run_dir(root, ds, m), "predictions.jsonl")))
    return agg if agg.get("F1") is not None else None


def significant(root, ds, base, m):
    # thiếu kết quả của phương pháp hoặc của gốc (ví dụ chưa chạy raw trên 2Wiki) thì chưa kiểm định được
    if m == base or not all(has(root, ds, x) for x in (base, m)):
        return False
    r = paired_bootstrap(load(run_dir(root, ds, base), "f1"), load(run_dir(root, ds, m), "f1"))
    return bool(r) and (r["lo"] > 0 or r["hi"] < 0)


def f(v, digits=2):
    return "–" if v is None else f"{v:.{digits}f}"


def ratio(v):
    """0.247 -> .247 để bảng bốn bộ vừa khổ giấy."""
    return "–" if v is None else ("1.00" if v > 0.9995 else f"{v:.3f}".lstrip("0"))


def pick(m, ds):
    return m.get(ds) if isinstance(m, dict) else m


def main_table(root, datasets, base, caption, label):
    datasets = [d for d in datasets if os.path.isdir(os.path.join(root, d))]
    if not datasets:
        return None
    table = [(name, m, {d: stats(root, d, pick(m, d)) for d in datasets}) for name, m in ROWS]
    table = [row for row in table if any(row[2].values())]
    best = {d: max((s[d]["F1"] for _, m, s in table if m != "oracle" and s[d]), default=None) for d in datasets}
    lines = [r"\begin{table*}[t]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{2.9pt}",
             r"\begin{tabular}{l" + "ccc" * len(datasets) + "}", r"\toprule",
             " & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{DS_NAMES.get(d, d)}}}" for d in datasets) + r" \\",
             "".join(rf"\cmidrule(lr){{{2 + 3 * i}-{4 + 3 * i}}}" for i in range(len(datasets))),
             "Method & " + " & ".join(["EM & F1 & Ratio"] * len(datasets)) + r" \\", r"\midrule"]
    for name, m, s_by_ds in table:
        cells = []
        for d in datasets:
            s = s_by_ds[d]
            if not s:
                cells += ["–", "–", "–"]
                continue
            f1 = f(s["F1"])
            if m != "oracle" and best[d] is not None and abs(s["F1"] - best[d]) < 1e-9:
                f1 = rf"\textbf{{{f1}}}"
            if significant(root, d, base, pick(m, d)):
                f1 += r"$^\dagger$"
            cells += [f(s["EM"]), f1, ratio(s["Ratio"])]
        lines.append(f"{name} & " + " & ".join(cells) + r" \\")
        if m == "oracle":
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}", rf"\caption{{{caption}}}", rf"\label{{{label}}}", r"\end{table*}"]
    return "\n".join(lines)


def read_cost(root, ds):
    path = os.path.join(root, f"cost_{ds}.csv")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return {r["method"]: float(r["vs_raw"]) for r in csv.DictReader(fh)}


def controls_table(root, datasets):
    datasets = [d for d in datasets if has(root, d, "itercomp_no_judge_nohistory")]
    if not datasets:
        return None
    lines = [r"\begin{table}[t]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{2.2pt}",
             r"\begin{tabular}{ll" + "c" * len(datasets) + "}", r"\toprule",
             "Verdict & History & " + " & ".join(DS_NAMES[d] for d in datasets) + r" \\", r"\midrule"]
    for verdict, history, m in CONTROLS:
        cells = []
        for d in datasets:
            s = stats(root, d, m)
            mark = r"$^\dagger$" if m != "itercomp" and significant(root, d, "itercomp", m) else ""
            cells.append("–" if not s else f(s["F1"]) + mark)
        if verdict is None:
            lines.append(r"\midrule")
        head = rf"\multicolumn{{2}}{{l}}{{{PLUS}}}" if verdict is None else f"{verdict} & {history}"
        lines.append(f"{head} & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}",
              r"\caption{F1 with and without the verdict and question history (row 1: IterCOMP). $^\dagger$: differs from it ($p<0.05$).}",
              r"\label{tab:controls}", r"\end{table}"]
    return "\n".join(lines)


def cost_table(root, datasets):
    cost = {d: read_cost(root, d) for d in datasets}
    datasets = [d for d in datasets if cost[d]]
    if not datasets:
        return None
    lines = [r"\begin{table}[!ht]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{2.2pt}",
             r"\begin{tabular}{l" + "c" * len(datasets) + "}", r"\toprule",
             "Method & " + " & ".join(DS_NAMES[d] for d in datasets) + r" \\", r"\midrule"]
    for m, desc in COST:
        if any(m in cost[d] for d in datasets):
            lines.append(f"{desc} & " + " & ".join(f(cost[d].get(m)) for d in datasets) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}",
              r"\caption{All input tokens of the judge and the reader per question, relative to Raw, counted with the reader's tokenizer.}",
              r"\label{tab:cost}", r"\end{table}"]
    return "\n".join(lines)


def ablation_table(root, ds="musique"):
    rows = [(m, desc, stats(root, ds, m)) for m, desc in ABLATION]
    if not any(s for _, _, s in rows):
        return None
    lines = [r"\begin{table}[!ht]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{2.4pt}",
             r"\begin{tabular}{lcccc}", r"\toprule", r"Configuration & EM & F1 & Ratio & \#LLM \\", r"\midrule"]
    for m, desc, s in rows:
        if not s:
            continue
        f1 = f(s["F1"]) + (r"$^\dagger$" if m != "itercomp" and significant(root, ds, "itercomp", m) else "")
        lines.append(f"{desc} & {f(s['EM'])} & {f1} & {ratio(s['Ratio'])} & {f(s['llm_calls'], 1)}" + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}",
              rf"\caption{{Ablation on {DS_NAMES.get(ds, ds)}. \#LLM: LLM calls per question. $^\dagger$: F1 differs from IterCOMP "
              r"(paired bootstrap, $p<0.05$, not corrected for multiple comparisons).}",
              r"\label{tab:ablation}", r"\end{table}"]
    return "\n".join(lines)


def hops_table(root):
    cols = ["raw", "itercomp", "itercomp_plus_v2"]
    blocks = []
    for ds, groups in HOPS:
        if not all(has(root, ds, m) for m in cols):
            continue
        runs = {m: {r["id"]: r for r in read_jsonl(os.path.join(run_dir(root, ds, m), "predictions.jsonl"))} for m in cols}
        lines = []
        for i, h in enumerate(groups):
            ids = [q for q, r in runs["raw"].items() if r.get("hops") == h]
            if ids:
                f1 = [100 * sum(runs[m][q]["f1"] for q in ids) / len(ids) for m in cols]
                lines.append(f"{DS_NAMES[ds] if i == 0 else ''} & {h} & {len(ids)} & " + " & ".join(f(v) for v in f1) + r" \\")
        blocks.append("\n".join(lines))
    if not blocks:
        return None
    return "\n".join([r"\begin{table}[!ht]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{3pt}",
                      r"\begin{tabular}{lrrrrr}", r"\toprule", rf"Dataset & Hops & $n$ & Raw & IterCOMP & {PLUS} \\", r"\midrule",
                      "\n\\midrule\n".join(blocks), r"\bottomrule", r"\end{tabular}",
                      r"\caption{F1 by hop count. For ViMQA we count the gold passages of a question. All HotpotQA questions have two hops.}",
                      r"\label{tab:hops}", r"\end{table}"])


def data_table(root):
    lines = []
    for ds, lang, total, paragraphs in DATA:
        if not has(root, ds, "raw"):
            continue
        rows = read_jsonl(os.path.join(run_dir(root, ds, "raw"), "predictions.jsonl"))
        hops = sorted({r["hops"] for r in rows if r.get("hops")})
        span = "--".join((str(hops[0]), str(hops[-1]))) if len(hops) > 1 and len(hops) == hops[-1] - hops[0] + 1 else ", ".join(map(str, hops))
        tokens = sum(r["n_tokens_raw"] for r in rows) / len(rows)
        lines.append(f"{DS_NAMES[ds]} & {lang} & {len(rows):,} of {total:,} & {paragraphs} & {tokens:,.0f} & {span}" + r" \\")
    if not lines:
        return None
    return "\n".join([r"\begin{table}[t]", r"\centering", r"\footnotesize", r"\setlength{\tabcolsep}{3pt}", r"\begin{tabular}{lcrrrc}",
                      r"\toprule", r"Dataset & Lang. & Questions & Para. & Tokens & Hops \\", r"\midrule", *lines, r"\bottomrule",
                      r"\end{tabular}", r"\caption{Evaluation data (averages per question).}", r"\label{tab:data}", r"\end{table}"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs")
    ap.add_argument("--base", default="raw", help="phương pháp làm gốc cho dấu † của bảng chính")
    ap.add_argument("--datasets", nargs="*", default=["musique", "2wiki", "hotpotqa", "vimqa"])
    args = ap.parse_args()

    out_dir = os.path.join(args.root, "tables")
    os.makedirs(out_dir, exist_ok=True)
    tables = {
        "main_all": main_table(
            args.root, args.datasets, args.base,
            r"EM, F1 (\%), and Ratio. ``Same budget'' lowers $k$ until the method keeps at least as many tokens as \itercompplus{}. "
            r"Bold: best F1 without gold evidence. $^\dagger$: F1 differs from Raw ($p<0.05$).", "tab:main"),
        "controls": controls_table(args.root, args.datasets),
        "cost": cost_table(args.root, args.datasets),
        "ablation": ablation_table(args.root),
        "hops": hops_table(args.root),
        "data": data_table(args.root),
    }
    for name, tex in tables.items():
        if tex is None:
            print(f"Bỏ qua {name}: chưa có kết quả")
            continue
        path = os.path.join(out_dir, f"{name}.tex")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(tex + "\n")
        print("Ghi", path)


if __name__ == "__main__":
    main()
