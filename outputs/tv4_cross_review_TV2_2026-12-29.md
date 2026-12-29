# LS-45 & LS-36 · Cross-Review of TV2 (Data, ViMQA, Error Analysis) — 29 December 2026

Reviewer: TV4 (`feat/tv4-sprint2-deliverables`, verifying `origin/main` at `aeb8d9e`).

## 1. ViMQA 300-Sample Results Verification (LS-45)

All six ViMQA runs (`raw`, `oracle`, `single_pass`, `llmlingua2`, `itercomp`, `itercomp_plus_v2`) were verified independently against `data/processed/vimqa_dev300.jsonl`:
- **Cohort integrity:** Every run has exactly **300 unique IDs** matching `vimqa_dev300.ids.txt` (100% match).
- **Metric recomputation:** Recomputing EM and F1 (`lang="vi"`) from predictions and processed answers matches every stored score within `0.0e+00`.
- **Consistency check (`outputs/RESULTS.md` and `tab:vimqa` in `report/sections/6_results.tex`):** **All EM, F1, Ratio, and LLM-call numbers match 100%:**

| Method | n | EM | F1 | Ratio (regex) | Avg. LLM calls | Wall s/q (16w) | Δ F1 vs Raw (95% CI, p) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Raw | 300 | 44.33 | 60.42 | 1.000 | 1.00 | 1.09 | baseline |
| Oracle | 300 | 53.33 | 72.94 | 0.182 | 1.00 | 0.16 | +12.52 [+8.06, +17.15], p < 0.0001 |
| Single-pass | 300 | 40.33 | 57.81 | 0.129 | 1.00 | 0.34 | -2.61 [-7.84, +2.67], p = 0.3296 |
| LLMLingua-2 (`rate=0.30`) | 300 | 23.33 | 33.37 | 0.162 | 1.00 | 2.04 | -27.05 [-32.87, -21.27], p < 0.0001 |
| IterCOMP | 300 | 43.00 | 60.91 | 0.141 | 2.36 | 0.84 | +0.49 [-4.48, +5.51], p = 0.8462 |
| IterCOMP+ (`itercomp_plus_v2`) | 300 | 44.67 | 63.84 | 0.176 | 3.68 | 1.48 | +3.42 [-1.24, +8.22], p = 0.1566 |

- **Additional verified paired bootstrap comparisons:**
  - `itercomp` vs `single_pass`: **+3.10 F1** (`[+0.68, +5.68]`, `p = 0.0116`, significant).
  - `itercomp_plus_v2` vs `itercomp`: **+2.93 F1** (`[+0.18, +5.76]`, `p = 0.0364`, significant).
  - `itercomp_plus_v2` vs `single_pass`: **+6.03 F1** (`[+2.56, +9.65]`, `p < 0.0001`, significant).
- **Appendix Data Examples (`report/sections/appendix.tex`):** Both cited examples exist verbatim in the processed cohorts:
  - ViMQA: `aebce1bf-35a3-4e0c-85c1-e59b24dfb48b` (*Diego Maradona nhỏ tuổi hơn Rutherford B. Hayes phải không?*, gold: `đúng`).
  - MuSiQue: `2hop__701895_752697` (*What administrative territorial entity is the owner of Ciudad Deportiva located?*, gold: `Tamaulipas`).

## 2. Minor Issues Flagged for TV2 / Overleaf (Actionable)

1. **`docs/data_stats.md` missing ViMQA row:** Still lists only the 3 English datasets. Add:
   `| vimqa | 300 | 10.0 | 34.4 | 1236 | 1.6 | 2: 300 | bridge: 300 |`
2. **`report/sections/5_setup.tex` paragraph counts:** Change `(20 for MuSiQue and 10 for 2WikiMultiHopQA, HotpotQA, and ViMQA)` to `(up to 20 for MuSiQue and up to 10 for ...)` because 7 MuSiQue samples have 18–19 paragraphs and 2 HotpotQA samples have 2–4.
3. **`report/sections/6_results.tex` macro consistency:** TV2 wrote `IterCOMP+ v2`; standardized to `\itercompplus{}` in `6_results.tex` to match `1_introduction.tex`, `4_method.tex`, `6_results_controls.tex`, and D21.
4. **`docs/decisions.md` numbering collision (`D23`):** TV2 used `D23` on `main` (28/12) while TV3's unmerged branch `feat/s2-8-decisions-rate` also uses `D23` (23/12). Renumber TV3's or TV2's entry to `D24` when TV3 merges.

## 3. Error Analysis Inter-Annotator Agreement (LS-36 + LS-29)

Ran `python scripts/agreement.py outputs/musique/itercomp/errors_TV4.csv outputs/musique/itercomp/errors_TV2.csv`:
- **Overlapping items (rows 31–50):** **20** (same 80 IDs in identical order).
- **Percent agreement:** **70.0%** (14/20).
- **Cohen's kappa:** **0.610** (substantial / *tốt*).
- **6 Disagreements:**
  - `3hop2__93066_88342_47738`: TV4 `E7` vs TV2 `E2` (question asks AL East winner; gold assumes Wild Card Yankees)
  - `2hop__24697_578772`: TV4 `E7` vs TV2 `E2` (question asks capital name Chang'an; gold uses dynasty Tang as surname)
  - `2hop__398344_85513`: TV4 `E7` vs TV2 `E5` (unheaded 2018/TBA/TBD episode table without reference date)
  - `3hop1__354480_834494_34109`: TV4 `E7` vs TV2 `E3` (asks administrative entity; gold is PBS callsign `KUAT-TV`)
  - `3hop1__652852_2053_5289`: TV4 `E2` vs TV2 `E5` (paragraph `EvRecall=1.0`, but Oriole acquisition sentence missing, `AnsInCtx=0`)
  - `2hop__61714_53995`: TV4 `E6` vs TV2 `E5` (Season 6 ep 4–5 identifies the same wedding as gold episode title "Niagara")
- **Pooled 80-sample distribution (TV4 primary on overlap):** E1: 2 (2.5%), E2: 16 (20.0%), E3: 27 (33.8%), E4: 1 (1.2%), E5: 13 (16.2%), E6: 14 (17.5%), E7: 7 (8.8%).
