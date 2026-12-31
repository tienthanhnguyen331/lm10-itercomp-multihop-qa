"""Sinh bảng LaTeX cho báo cáo từ outputs/<dataset>/<method>/predictions.jsonl.  Owner: TV4.

  python scripts/make_tables.py                       # ghi outputs/tables/{main_en,vimqa,ablation}.tex
  python scripts/make_tables.py --root outputs --base raw

- Bảng chính: mỗi dataset 3 cột EM / F1 / Ratio; dòng = phương pháp.
  † = F1 chênh lệch có ý nghĩa so với --base (paired bootstrap, KTC 95% không chứa 0).
  In đậm F1 cao nhất (không tính Oracle vì Oracle dùng bằng chứng vàng).
- Bảng ablation: MuSiQue, các cấu hình abl_* + itercomp_no_judge + single_pass so với itercomp.
Cần \\usepackage{booktabs} trong main.tex. Thiếu thư mục nào thì ô đó in "–".
"""
import argparse
import os

import _bootstrap  # noqa: F401
from significance import load, paired_bootstrap

from lm10.metrics import aggregate
from lm10.utils import read_jsonl

NAMES = {
    "oracle": "Oracle", "raw": "Raw", "single_pass": "Single-pass", "selective_context": "Selective-Context",
    "llmlingua2": "LLMLingua-2", "longllmlingua": "LongLLMLingua", "itercomp": "IterCOMP",
    "itercomp_plus_v2": "IterCOMP+ (ours)",
}
ORDER = ["oracle", "raw", "single_pass", "selective_context", "llmlingua2", "longllmlingua", "itercomp", "itercomp_plus_v2"]
DS_NAMES = {"musique": "MuSiQue", "2wiki": "2WikiMQA", "hotpotqa": "HotpotQA", "vimqa": "ViMQA"}
ABLATION = [
    ("itercomp", r"IterCOMP ($\lambda$=0.6, $k$=90, $T$=5)"),
    ("abl_sem_only", r"Only $S_{sem}$ ($\lambda$=1)"),
    ("abl_lex_only", r"Only $S_{lex}$ ($\lambda$=0)"),
    ("abl_k80", r"$k$=80"),
    ("abl_k85", r"$k$=85"),
    ("abl_k95", r"$k$=95"),
    ("abl_iter1", r"$T$=1"),
    ("abl_iter2", r"$T$=2"),
    ("abl_iter3", r"$T$=3"),
    ("itercomp_no_judge", "w/o answerability judge"),
    ("single_pass", "w/o iteration (Single-pass)"),
    ("single_pass_matched", "Single-pass, tokens of IterCOMP+"),              # D27
    ("itercomp_raw_scores", "w/o min-max normalization"),                     # D27
    ("itercomp_literal", r"w/o min-max and titles, $\geq P_k$"),              # D27: đúng từng chữ của bài báo
    ("itercomp_plus_neighbors_only", r"+ neighbor sentences ($\pm$1)"),   # v1 (D21): kết quả âm
    ("itercomp_plus_concat_only", "+ question in every query"),
    ("itercomp_plus", "+ both"),
    ("itercomp_plus_v2", "IterCOMP+ (ours)"),
]


def run_dir(root, ds, m):
    return os.path.join(root, ds, m)


def stats(root, ds, m):
    path = os.path.join(run_dir(root, ds, m), "predictions.jsonl")
    if not os.path.exists(path):
        return None
    agg = aggregate(read_jsonl(path))
    return agg if agg.get("F1") is not None else None


def significant(root, ds, base, m):
    # thiếu kết quả của phương pháp hoặc của gốc (ví dụ chưa chạy raw trên 2Wiki) thì chưa kiểm định được
    if m == base or not all(os.path.exists(os.path.join(run_dir(root, ds, x), "predictions.jsonl")) for x in (base, m)):
        return False
    r = paired_bootstrap(load(run_dir(root, ds, base), "f1"), load(run_dir(root, ds, m), "f1"))
    return bool(r) and (r["lo"] > 0 or r["hi"] < 0)


def f(v, digits=2):
    return "–" if v is None else f"{v:.{digits}f}"


def main_table(root, datasets, base, caption, label):
    datasets = [d for d in datasets if os.path.isdir(os.path.join(root, d))]
    if not datasets:
        return None
    methods = [m for m in ORDER if any(stats(root, d, m) for d in datasets)]
    best = {d: max((stats(root, d, m)["F1"] for m in methods if m != "oracle" and stats(root, d, m)), default=None)
            for d in datasets}
    lines = [r"\begin{table*}[t]", r"\centering", r"\small",
             r"\begin{tabular}{l" + "ccc" * len(datasets) + "}", r"\toprule",
             " & " + " & ".join(rf"\multicolumn{{3}}{{c}}{{{DS_NAMES.get(d, d)}}}" for d in datasets) + r" \\",
             "".join(rf"\cmidrule(lr){{{2 + 3 * i}-{4 + 3 * i}}}" for i in range(len(datasets))),
             "Method & " + " & ".join(["EM & F1 & Ratio"] * len(datasets)) + r" \\", r"\midrule"]
    for m in methods:
        cells = []
        for d in datasets:
            s = stats(root, d, m)
            if not s:
                cells += ["–", "–", "–"]
                continue
            f1 = f(s["F1"])
            if m != "oracle" and best[d] is not None and abs(s["F1"] - best[d]) < 1e-9:
                f1 = rf"\textbf{{{f1}}}"
            if significant(root, d, base, m):
                f1 += r"$^\dagger$"
            cells += [f(s["EM"]), f1, f(s["Ratio"], 3)]
        lines.append(f"{NAMES.get(m, m)} & " + " & ".join(cells) + r" \\")
        if m == "oracle":
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}", rf"\caption{{{caption}}}", rf"\label{{{label}}}", r"\end{table*}"]
    return "\n".join(lines)


def ablation_table(root, ds="musique"):
    rows = [(m, desc, stats(root, ds, m)) for m, desc in ABLATION]
    if not any(s for _, _, s in rows):
        return None
    lines = [r"\begin{table}[t]", r"\centering", r"\small", r"\begin{tabular}{lcccc}", r"\toprule",
             r"Configuration & EM & F1 & Ratio & \#LLM \\", r"\midrule"]
    for m, desc, s in rows:
        if not s:
            continue
        f1 = f(s["F1"]) + (r"$^\dagger$" if m != "itercomp" and significant(root, ds, "itercomp", m) else "")
        lines.append(f"{desc} & {f(s['EM'])} & {f1} & {f(s['Ratio'], 3)} & {f(s['llm_calls'], 1)}" + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}",
              rf"\caption{{Ablation on {DS_NAMES.get(ds, ds)}. $^\dagger$: F1 differs significantly from IterCOMP (paired bootstrap, $p<0.05$).}}",
              r"\label{tab:ablation}", r"\end{table}"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs")
    ap.add_argument("--base", default="raw", help="phương pháp làm gốc cho dấu †")
    ap.add_argument("--en", nargs="*", default=["musique", "2wiki", "hotpotqa"])
    args = ap.parse_args()

    out_dir = os.path.join(args.root, "tables")
    os.makedirs(out_dir, exist_ok=True)
    tables = {
        "main_en": main_table(args.root, args.en, args.base,
                              r"Results on three English datasets (reader: Llama-3.1-8B-Instruct). EM and F1 in \%; Ratio = compressed / original tokens. "
                              r"$^\dagger$: F1 differs significantly from Raw (paired bootstrap, $p<0.05$).", "tab:main"),
        "vimqa": main_table(args.root, ["vimqa"], args.base,
                            r"Results on ViMQA (reader: Qwen2.5-7B-Instruct). $^\dagger$: F1 differs significantly from Raw ($p<0.05$).",
                            "tab:vimqa"),
        "ablation": ablation_table(args.root),
    }
    for name, tex in tables.items():
        if tex is None:
            print(f"Bỏ qua {name}: chưa có kết quả")
            continue
        if name == "vimqa":
            tex = tex.replace(r"\begin{table*}", r"\begin{table}").replace(r"\end{table*}", r"\end{table}")
        path = os.path.join(out_dir, f"{name}.tex")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(tex + "\n")
        print("Ghi", path)


if __name__ == "__main__":
    main()
