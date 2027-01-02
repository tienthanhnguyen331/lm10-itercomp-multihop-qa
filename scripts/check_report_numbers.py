"""Dò số trong phần chữ của báo cáo: tính lại từ outputs/ rồi so với câu đang viết trong report/sections/*.tex.  Owner: TV1.

  python scripts/check_report_numbers.py            # vài giây, không cần GPU

Mỗi dòng in một trong bốn kết quả:
  ĐÚNG         số trong câu khớp với số tính lại.
  SAI          câu vẫn còn trong bài nhưng số không khớp: sửa bài.
  ĐÃ ĐỔI CHỮ   không tìm thấy nguyên văn câu này: ai vừa sửa câu thì tự dò số rồi cập nhật câu mẫu ở dưới.
  CHỜ ĐẾM      số token trong outputs/ còn là số ước lượng, chờ recount_tokens.py (bước khoá số của TV4).
Chạy lại sau khi khoá số và trước khi nộp. Bảng trong report/tables/ do make_tables.py sinh nên không dò ở đây.
"""
import argparse
import csv
import json
import os
import re
import sys

import _bootstrap  # noqa: F401
from final_checks import Runs
from significance import paired_bootstrap

from lm10.utils import read_jsonl

EN, ALL = ("musique", "2wiki", "hotpotqa"), ("musique", "2wiki", "hotpotqa", "vimqa")
PLUS, MATCHED = "itercomp_plus_v2", "single_pass_matched"
SAME_BUDGET = {"musique": "abl_k85", "2wiki": "abl_k65", "hotpotqa": "abl_k80", "vimqa": "abl_k85"}
EVERY_K = {"musique": ["abl_k95", "itercomp", "abl_k85", "abl_k80"], "2wiki": ["itercomp", "abl_k80", "abl_k75", "abl_k70", "abl_k65"],
           "hotpotqa": ["itercomp", "abl_k85", "abl_k80"]}   # mọi mức k của IterCOMP đã chạy cho tiếng Anh
IMPL = ("itercomp_raw_scores", "itercomp_literal")


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="outputs")
    ap.add_argument("--report", default="report")
    args = ap.parse_args()
    runs = Runs(args.root)
    text = {}
    for name in sorted(os.listdir(os.path.join(args.report, "sections"))):
        if name.endswith(".tex"):
            with open(os.path.join(args.report, "sections", name), encoding="utf-8") as fh:
                text[name[:-4]] = re.sub(r"(?m)^%.*$", "", fh.read()).replace("\\itercompplus{}", "IterCOMP+")
    count = {"ĐÚNG": 0, "SAI": 0, "ĐÃ ĐỔI CHỮ": 0, "CHỜ ĐẾM": 0}

    def check(section, sentence, ok, found):
        """ok = None: số token trong outputs/ còn là số ước lượng, phải chạy recount_tokens.py rồi mới so được."""
        state = "ĐÃ ĐỔI CHỮ" if sentence not in text.get(section, "") else "CHỜ ĐẾM" if ok is None else ("ĐÚNG" if ok else "SAI")
        count[state] += 1
        print(f"{state:<11}{section:<22}{sentence[:95]}" + ("" if state == "ĐÚNG" else f"\n{'':<33}tính lại: {found}"))

    def rows(ds, m):
        return runs.get(ds, m)

    def diff(ds, a, b, ids=None, key="f1"):
        """Trung bình của b trừ a (điểm %), KTC 95% và p."""
        ra, rb = rows(ds, a), rows(ds, b)
        ids = ids or list(ra)
        return paired_bootstrap({i: 100 * ra[i][key] for i in ids}, {i: 100 * rb[i][key] for i in ids})

    def val(r, digits=2):
        return f"{r['diff']:.{digits}f}"

    def span(rs, digits=2):
        return f"{min(r['diff'] for r in rs):.{digits}f}", f"{max(r['diff'] for r in rs):.{digits}f}"

    def sig(r):
        return r["lo"] > 0 or r["hi"] < 0

    def seconds(ds, m):
        log = read_jsonl(os.path.join(args.root, ds, m, "timing.jsonl"))
        return sum(x["wall_sec"] for x in log) / sum(x["n_new"] for x in log)

    def cost(ds, m, col):
        with open(os.path.join(args.root, f"cost_{ds}.csv"), encoding="utf-8") as fh:
            return next(float(r[col]) for r in csv.DictReader(fh) if r["method"] == m)

    def full(r):
        return r["evidence_recall"] == 1

    # --- so sánh chính
    gain = {d: diff(d, "itercomp", PLUS) for d in ALL}
    check("6_results", "by 9.16 F1 points on MuSiQue, 9.50 on 2Wiki, 7.52 on HotpotQA, and 3.72 on ViMQA (all $p<0.001$)",
          [val(gain[d]) for d in ALL] == ["9.16", "9.50", "7.52", "3.72"] and all(r["p"] < .001 for r in gain.values()), gain)
    check("8_summary", "by 7.52--9.50 points in English and 3.72 in Vietnamese", span([gain[d] for d in EN]) == ("7.52", "9.50"), gain)
    for s in ("abstract", "1_introduction"):
        check(s, "gains 7.5--9.5 F1 points over IterCOMP in English and 3.7 in Vietnamese",
              span([gain[d] for d in EN], 1) == ("7.5", "9.5") and val(gain["vimqa"], 1) == "3.7", gain)
    raw = {d: diff(d, "raw", PLUS) for d in ALL}
    three = [raw[d] for d in ("musique", "2wiki", "vimqa")]
    check("6_results", "beats Raw by 5.01--6.96 points on three datasets ($p\\le 0.002$) and does not differ significantly on HotpotQA ($-1.04$, $p=0.49$)",
          span(three) == ("5.01", "6.96") and max(r["p"] for r in three) <= .002 and val(raw["hotpotqa"]) == "-1.04"
          and f"{raw['hotpotqa']['p']:.2f}" == "0.49", raw)
    base = [diff(d, m, "itercomp") for d in ALL for m in ("single_pass", "llmlingua2")]
    check("6_results", "beats Single-pass and LLMLingua-2 everywhere ($p\\le 0.001$), but at its default $k$ it never beats Raw significantly",
          all(r["diff"] > 0 and r["p"] <= .001 for r in base) and all(diff(d, "raw", "itercomp")["lo"] <= 0 for d in ALL), base)
    kept = [mean(r["answer_in_context"] for r in rows("2wiki", m).values() if r["answer_in_context"] is not None) for m in ("longllmlingua", "llmlingua2")]
    check("appendix", "only 21\\% of its outputs still contain the answer string (LLMLingua-2: 43\\%)", [f"{x:.0%}" for x in kept] == ["21%", "43%"], kept)

    # --- cùng mức token
    once = {d: diff(d, MATCHED, PLUS) for d in ALL}
    check("6_results", "by 7.51, 8.02, 5.89, and 2.47 points ($p\\le 0.015$)",
          [val(once[d]) for d in ALL] == ["7.51", "8.02", "5.89", "2.47"] and max(r["p"] for r in once.values()) <= .015, once)
    same = {d: diff(d, SAME_BUDGET[d], PLUS) for d in ALL}
    check("6_results", "by 6.70, 8.76, and 4.49 points ($p<0.01$), but its 1.35-point lead on ViMQA is not significant ($p=0.21$)",
          [val(same[d]) for d in ALL] == ["6.70", "8.76", "4.49", "1.35"] and max(same[d]["p"] for d in EN) < .01
          and f"{same['vimqa']['p']:.2f}" == "0.21", same)
    every = [diff(d, m, PLUS) for d in EN for m in EVERY_K[d]]
    check("appendix", "beats IterCOMP at every $k$ that we tried, by at least 4.49 points ($p<0.02$)",
          f"{min(r['diff'] for r in every):.2f}" == "4.49" and max(r["p"] for r in every) < .02, every)
    loop = {d: diff(d, MATCHED, SAME_BUDGET[d]) for d in ALL}
    check("6_results", "($-0.75$ to $+1.40$ points, significant only on HotpotQA)",
          span(loop.values()) == ("-0.75", "1.40") and [d for d in ALL if sig(loop[d])] == ["hotpotqa"], loop)
    k = {d: json.load(open(os.path.join(args.root, d, MATCHED, "match.json"), encoding="utf-8"))["k"] for d in ALL}
    check("appendix", "$k=80$, $64$, $80$, and $86$ for Single-pass and $k=85$, $65$, $80$, and $85$ for IterCOMP",
          list(k.values()) == [80, 64, 80, 86], k)

    # --- chi phí
    lo_hi = {m: [cost(d, m, "vs_raw") for d in ALL] for m in ("itercomp", PLUS)}
    check("6_results", "reads 0.50--0.83 times as many tokens as Raw, but IterCOMP+ reads 1.10--2.61 times as many",
          [f"{f(lo_hi[m]):.2f}" for m in lo_hi for f in (min, max)] == ["0.50", "0.83", "1.10", "2.61"], lo_hi)
    check("abstract", "reads 1.1--2.6 times as many tokens", [f"{f(lo_hi[PLUS]):.1f}" for f in (min, max)] == ["1.1", "2.6"], lo_hi[PLUS])
    slow = [seconds(d, PLUS) / seconds(d, "raw") for d in ALL]
    check("6_results", "takes 1.3--3.2 times as long", [f"{f(slow):.1f}" for f in (min, max)] == ["1.3", "3.2"], slow)
    calls = {m: [mean(r["n_llm_calls"] for r in rows(d, m).values()) for d in ALL] for m in (PLUS, "itercomp")}
    check("8_summary", "3.6--4.9 LLM calls per question instead of 2.3--3.2",
          [f"{f(calls[m]):.1f}" for m in calls for f in (min, max)] == ["3.6", "4.9", "2.3", "3.2"], calls)
    ratio = [mean(r["ratio"] for r in rows(d, PLUS).values()) for d in ALL]
    check("abstract", "With 18--40\\% of the context", .17 <= min(ratio) < .185 and .39 <= max(ratio) < .405, ratio)

    # --- judge và hai đối chứng
    yes = {d: [r for r in rows(d, "itercomp").values() if r["stop_reason"] == "answerable"] for d in ALL}
    accept = [len(yes[d]) / len(rows(d, "itercomp")) for d in EN]
    check("1_introduction", "accepts the evidence in 48--86\\% of the runs", [f"{f(accept):.0%}" for f in (min, max)] == ["48%", "86%"], accept)
    right = [mean(full(r) for r in yes[d]) for d in ALL]
    check("6_results", "only 49--51\\% of the contexts that the judge accepts hold all gold evidence (82\\% on ViMQA)",
          [f"{f(right[:3]):.0%}" for f in (min, max)] == ["49%", "51%"] and f"{right[3]:.0%}" == "82%", right)
    other = [r["stop_reason"] == "repeated_query" for d in EN for r in rows(d, "itercomp").values() if r["stop_reason"] != "answerable"]
    check("6_results", "Almost all other runs end on a repeated question", mean(other) > .95, mean(other))
    drop = {d: diff(d, "itercomp", "itercomp_no_judge_nohistory") for d in ALL}
    check("6_results_controls", "This alone adds 4.45--7.46 points (all $p<0.001$)", span(drop.values()) == ("4.45", "7.46")
          and all(r["p"] < .001 for r in drop.values()), drop)
    hist = {d: diff(d, "itercomp", "itercomp_history") for d in ALL}
    check("6_results_controls", "This alone adds 0.82--3.26, significantly only on 2Wiki and HotpotQA",
          span(hist.values()) == ("0.82", "3.26") and [d for d in ALL if sig(hist[d])] == ["2wiki", "hotpotqa"], hist)
    both = {d: diff(d, PLUS, "itercomp_no_judge") for d in ALL}
    less = [1 - cost(d, "itercomp_no_judge", "total_tokens") / cost(d, PLUS, "total_tokens") for d in ALL]
    check("6_results_controls", "the control matches IterCOMP+ in English ($p>0.45$) while reading 14--21\\% fewer tokens",
          min(both[d]["p"] for d in EN) > .45 and [f"{f(less[:3]):.0%}" for f in (min, max)] == ["14%", "21%"], (both, less))
    check("6_results_controls", "1.85 points higher ($p=0.048$) but reads 32\\% more", val(both["vimqa"]) == "1.85"
          and f"{both['vimqa']['p']:.3f}" == "0.048" and f"{-less[3]:.0%}" == "32%", (both["vimqa"], less[3]))

    # --- hỏi thêm vòng khi vòng 1 đã đủ / chưa đủ
    first = {d: {i: full(r) for i, r in rows(d, "single_pass").items()} for d in ALL}
    done = {d: diff(d, "itercomp", PLUS, [i for i in first[d] if first[d][i]]) for d in ALL}
    todo = {d: diff(d, "itercomp", PLUS, [i for i in first[d] if not first[d][i]]) for d in ALL}
    check("6_results", "9.45 points below IterCOMP on 2Wiki and 3.59 below it on HotpotQA ($p<0.01$), with no significant change on MuSiQue and ViMQA",
          (val(done["2wiki"]), val(done["hotpotqa"])) == ("-9.45", "-3.59") and max(done[d]["p"] for d in ("2wiki", "hotpotqa")) < .01
          and not any(sig(done[d]) for d in ("musique", "vimqa")), done)
    check("6_results", "gains 12.5--17.6 points on every dataset", span(todo.values(), 1) == ("12.5", "17.6") and all(map(sig, todo.values())), todo)

    # --- cách cài, ablation, số bước
    impl = [diff(d, "itercomp", m) for d in EN for m in IMPL]
    beat = [diff(d, m, PLUS) for d in EN for m in IMPL]
    check("6_results_controls", "does not change significantly (Table~\\ref{tab:ablation}), and IterCOMP+ beats both versions by 7.56--11.65 points in English ($p<0.001$)",
          not any(map(sig, impl)) and span(beat) == ("7.56", "11.65") and all(r["p"] < .001 for r in beat), (impl, beat))
    f1 = {m: 100 * mean(r["f1"] for r in rows("musique", m).values()) for m in ("abl_k95", "abl_k80", "abl_iter1", "abl_iter2", "itercomp")}
    check("appendix", "raises the F1 of IterCOMP from 29.53 to 40.79", (f"{f1['abl_k95']:.2f}", f"{f1['abl_k80']:.2f}") == ("29.53", "40.79"), f1)
    check("appendix", "A second round adds 4.35 points, and further rounds add less than one",
          f"{f1['abl_iter2'] - f1['abl_iter1']:.2f}" == "4.35" and f1["itercomp"] - f1["abl_iter2"] < 1, f1)
    sem = diff("musique", "itercomp", "abl_sem_only")
    check("appendix", "beat the dual score by 3.36 points ($p=0.03$, uncorrected)", (val(sem), f"{sem['p']:.2f}") == ("3.36", "0.03"), sem)
    hop = {h: diff("musique", "itercomp", PLUS, [i for i, r in rows("musique", "raw").items() if r["hops"] == h]) for h in (2, 3, 4)}
    check("6_results", "about ten points on two- and three-hop MuSiQue questions", all(9.5 < hop[h]["diff"] < 10.5 for h in (2, 3)), hop)
    check("6_results", "($+3.12$, 95\\% CI $[-3.92,10.78]$", (val(hop[4]), f"{hop[4]['lo']:.2f}", f"{hop[4]['hi']:.2f}") == ("3.12", "-3.92", "10.78"), hop[4])
    data = {s["id"]: s for s in read_jsonl("data/processed/vimqa_dev_full.jsonl")}
    seen = {s["id"] for s in read_jsonl("data/processed/vimqa_dev300.jsonl")}
    one, two = ([i for i, s in data.items() if s["hops"] == h] for h in (1, 2))
    fresh = [i for i in two if i not in seen]
    r1, r2, r3 = (diff("vimqa", "itercomp", PLUS, ids) for ids in (one, two, fresh))
    check("6_results", "the 377 one-passage questions barely gain ($+0.42$, $p=0.63$), while the 626 two-passage questions gain 5.71 ($p<0.001$)",
          (len(one), len(two), val(r1), f"{r1['p']:.2f}", val(r2)) == (377, 626, "0.42", "0.63", "5.71") and r2["p"] < .001, (r1, r2))
    check("6_results", "We set this hypothesis before running 436 of them, and it holds ($+5.47$, $p<0.001$)", len(fresh) == 436 and val(r3) == "5.47" and r3["p"] < .001, r3)
    yn = sum(str(s["answers"][0]).strip().lower() in ("đúng", "không", "có") for s in data.values())
    check("5_setup", "377 questions (38\\%) need only one passage, and 303 (30\\%) have yes/no answers",
          (len(one), yn, f"{len(one) / len(data):.0%}", f"{yn / len(data):.0%}") == (377, 303, "38%", "30%"), (len(one), yn))

    # --- ba ví dụ trong phần định tính (Hình 1 là câu thứ nhất)
    hard, good, worse = "2hop__822965_165304", "2hop__543050_245420", "5f1e6610092a11ebbdaeac1f6bf848b6"
    solved = [m for m in sorted(os.listdir(os.path.join(args.root, "musique"))) if os.path.exists(os.path.join(args.root, "musique", m, "predictions.jsonl"))
              and rows("musique", m).get(hard, {}).get("em") == 1]
    size = {m: rows("musique", m)[hard]["n_tokens_compressed"] for m in ("raw", "oracle")}
    estimated = size["raw"] == 1885   # đếm bằng regex, chưa phải tokenizer của reader
    check("fig_example", "20 paragraphs, 2,122 tokens", None if estimated else size["raw"] == 2122, size)
    check("fig_example", "(83 tokens)", None if estimated else size["oracle"] == 83, size)
    check("fig_example", "our reader wrongly says Bernard Braden", rows("musique", "raw")[hard]["pred"] == "Bernard Braden", rows("musique", "raw")[hard]["pred"])
    check("6_results", "defeats every method except Oracle", solved == ["oracle"], solved)
    check("6_results", "its neighbor, Citrus Heights", (rows("musique", "itercomp")[good]["em"], rows("musique", PLUS)[good]["em"]) == (0, 1), good)
    tok = [rows("2wiki", m)[worse]["n_tokens_compressed"] for m in ("itercomp", PLUS)]
    check("6_results", "This doubles the context, and the reader picks the wrong album",
          (rows("2wiki", "itercomp")[worse]["em"], rows("2wiki", PLUS)[worse]["em"]) == (1, 0) and 1.8 < tok[1] / tok[0] < 2.3, tok)

    # --- lỗi và hướng phát triển
    bad = [mean(full(r) for r in rows(d, PLUS).values() if r["em"] == 0) for d in ALL]
    check("6_results", "63--85\\% of its EM errors have all gold evidence", [f"{f(bad):.0%}" for f in (min, max)] == ["63%", "85%"], bad)
    gap = [diff(d, PLUS, "oracle", [i for i, r in rows(d, PLUS).items() if full(r)]) for d in ALL]
    check("7_conclusion", "trails Oracle by 2.7--9.6 F1 points", span(gap, 1) == ("2.7", "9.6"), gap)
    codes = {}
    for who, keep in (("TV2", range(50, 80)), ("TV4", range(0, 50))):
        with open(os.path.join(args.root, "musique", "itercomp", f"errors_{who}.csv"), encoding="utf-8-sig") as fh:
            for i, r in enumerate(csv.DictReader(fh)):
                if i in keep:
                    codes[r["id"]] = r["error_code"]
    share = {c: sum(v == c for v in codes.values()) / len(codes) for c in ("E2", "E3")}
    check("6_results", "follow-up questions (34\\%) and premature stopping (20\\%)", len(codes) == 80
          and (f"{share['E3']:.0%}", f"{share['E2']:.0%}") == ("34%", "20%"), share)

    print("\n" + ", ".join(f"{name}: {n}" for name, n in count.items()))
    return 1 if count["SAI"] else 0


if __name__ == "__main__":
    sys.exit(main())
