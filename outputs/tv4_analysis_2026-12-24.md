# TV4 results and review — 24 December 2026

This snapshot uses GitHub main at `f7676e6`. Ratios are regex estimates. Full-cohort comparisons require unique IDs matching the complete 500-question English or 300-question Vietnamese cohort.

Across 24 complete runs and four pilots, all 12,140 predictions matched their source questions and unique IDs within each run. Recomputing EM and F1 from the processed answers reproduced every stored score within 0.000001. Pilots are excluded from the comparisons below. The running Kaggle ablations are outside this snapshot.

## Coverage

| Dataset | Complete headline methods | Missing for the headline table |
| --- | --- | --- |
| MuSiQue | Oracle, Raw, Single-pass, LLMLingua-2, LongLLMLingua, IterCOMP, IterCOMP+ (ours) | Complete |
| 2WikiMultiHopQA | Oracle, Raw, Single-pass, LLMLingua-2, IterCOMP, IterCOMP+ (ours) | LongLLMLingua (0/500) |
| HotpotQA | IterCOMP, IterCOMP+ (ours) | Oracle (50/500), Raw (50/500), Single-pass (0/500), LLMLingua-2 (0/500), LongLLMLingua (0/500) |
| ViMQA | 0/6 | Oracle (0/300), Raw (20/300), Single-pass (0/300), LLMLingua-2 (0/300), IterCOMP (20/300), IterCOMP+ (ours) (0/300) |

The eight missing MuSiQue ablations are `itercomp_no_judge`, `abl_sem_only`, `abl_lex_only`, `abl_k80`, `abl_k95`, `abl_iter1`, `abl_iter2`, and `abl_iter3`. The base setting, Single-pass, `abl_k85`, and all three IterCOMP+ prototype configurations are available.

## Paired F1 results

Differences are in F1 points. Intervals use 10,000 paired bootstrap resamples of question IDs. The table is restricted to complete English cohorts.

| Dataset | Comparison against baseline | Baseline | Δ F1 | 95% CI | p |
| --- | --- | --- | ---: | --- | ---: |
| MuSiQue | `itercomp` | `raw` | -2.20 | [-6.36, +1.84] | 0.2904 |
| MuSiQue | `itercomp` | `longllmlingua` | +2.86 | [-1.36, +6.93] | 0.1826 |
| MuSiQue | `itercomp` | `single_pass` | +5.19 | [+2.65, +7.73] | <0.001 |
| MuSiQue | `itercomp` | `llmlingua2` | +12.87 | [+8.70, +16.99] | <0.001 |
| MuSiQue | `itercomp_plus_v2` | `longllmlingua` | +12.02 | [+7.89, +16.13] | <0.001 |
| 2WikiMultiHopQA | `itercomp` | `raw` | -3.57 | [-8.06, +0.93] | 0.1246 |
| 2WikiMultiHopQA | `itercomp` | `single_pass` | +6.62 | [+4.22, +9.06] | <0.001 |
| 2WikiMultiHopQA | `itercomp` | `llmlingua2` | +10.71 | [+5.95, +15.55] | <0.001 |
| MuSiQue | `itercomp_plus_v2` | `raw` | +6.96 | [+3.23, +10.57] | <0.001 |
| 2WikiMultiHopQA | `itercomp_plus_v2` | `raw` | +5.92 | [+2.01, +9.87] | 0.0020 |
| MuSiQue | `itercomp_plus_v2` | `itercomp` | +9.16 | [+6.12, +12.33] | <0.001 |
| HotpotQA | `itercomp_plus_v2` | `itercomp` | +7.52 | [+4.48, +10.73] | <0.001 |
| 2WikiMultiHopQA | `itercomp_plus_v2` | `itercomp` | +9.50 | [+5.43, +13.53] | <0.001 |
| MuSiQue | `itercomp_plus_v2` | `abl_k85` | +6.70 | [+3.31, +10.04] | <0.001 |
| HotpotQA | `itercomp_plus_v2` | `abl_k80` | +4.49 | [+1.58, +7.48] | 0.0028 |
| MuSiQue | `abl_k85` | `itercomp` | +2.46 | [-0.41, +5.36] | 0.0922 |
| MuSiQue | `itercomp_plus` | `itercomp` | -0.48 | [-3.07, +2.20] | 0.7310 |
| MuSiQue | `itercomp_plus_neighbors_only` | `itercomp` | +0.29 | [-2.28, +2.81] | 0.8046 |
| MuSiQue | `itercomp_plus_concat_only` | `itercomp` | -1.73 | [-3.69, +0.21] | 0.0832 |

MuSiQue and HotpotQA controls use slightly more reader context than IterCOMP+. On 2Wiki, the largest recorded control still retains less context than IterCOMP+ (0.321 versus 0.396). LS-24 owns the additional 2Wiki controls.

## Performance by hop count

Each difference compares IterCOMP+ with IterCOMP on exactly the same IDs within that group. Intervals use 10,000 paired resamples with NumPy seed 42. These exploratory comparisons have no adjustment for multiple testing. Differences use unrounded scores.

| Dataset | Hop | n | Raw | IterCOMP | IterCOMP+ | Δ F1 | 95% CI | p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| MuSiQue | 2 | 282 | 42.13 | 40.19 | 50.54 | +10.35 | [+6.35, +14.49] | <0.001 |
| MuSiQue | 3 | 140 | 40.03 | 33.09 | 43.22 | +10.13 | [+3.52, +16.78] | 0.0028 |
| MuSiQue | 4 | 78 | 26.99 | 32.36 | 35.48 | +3.12 | [-3.92, +10.78] | 0.3960 |
| 2WikiMultiHopQA | 2 | 388 | 51.85 | 47.81 | 56.14 | +8.33 | [+4.07, +12.62] | <0.001 |
| 2WikiMultiHopQA | 4 | 112 | 58.26 | 56.30 | 69.85 | +13.54 | [+3.46, +23.91] | 0.0086 |

Only the four-hop MuSiQue interval includes zero. The wide four-hop intervals limit conclusions about how the gains vary with hop count.

## Calls and wall-clock throughput

Wall-clock seconds per question come from timing logs with 16 workers. The MuSiQue IterCOMP timing was measured on the 450-question resume chunk, while its quality and call averages use all 500.

| Dataset | Method | Avg. rounds | Avg. LLM calls | Wall seconds per question | Timed questions |
| --- | --- | ---: | ---: | ---: | ---: |
| MuSiQue | Raw | — | 1.00 | 2.38 | 500 |
| MuSiQue | Single-pass | 1.00 | 1.00 | 0.77 | 500 |
| MuSiQue | LLMLingua-2 | — | 1.00 | 4.53 | 500 |
| MuSiQue | IterCOMP | 2.21 | 3.21 | 1.54 | 450 |
| MuSiQue | IterCOMP+ (ours) | 3.75 | 4.75 | 3.14 | 500 |
| 2WikiMultiHopQA | Raw | — | 1.00 | 0.69 | 500 |
| 2WikiMultiHopQA | Single-pass | 1.00 | 1.00 | 0.38 | 500 |
| 2WikiMultiHopQA | LLMLingua-2 | — | 1.00 | 2.37 | 500 |
| 2WikiMultiHopQA | IterCOMP | 1.54 | 2.54 | 0.77 | 500 |
| 2WikiMultiHopQA | IterCOMP+ (ours) | 3.85 | 4.85 | 2.21 | 500 |
| HotpotQA | IterCOMP | 1.27 | 2.27 | 0.69 | 500 |
| HotpotQA | IterCOMP+ (ours) | 3.46 | 4.46 | 2.01 | 500 |

For runs split into chunks, throughput uses summed wall time divided by summed new questions. MuSiQue LongLLMLingua ran with one worker (6.15 seconds per question), so it is excluded from the 16-worker comparison.

## Error analysis

The TV4 analysis labels the first 50 of the 80 sampled MuSiQue IterCOMP EM failures. Each label was assigned with AI assistance after reviewing the question, prediction, trace, and evidence. For the shared cases, the TV4 row-level labels must remain private until TV2 submits their independent labels. The counts below cover TV4 only. Agreement and the planned 80-case pooled distribution are pending.

The sample reproduces the seed-42 shuffle of 370 EM failures. All 80 IDs, questions, answers, predictions, context excerpts and follow-ups match the source. Five draft labels changed to E7 after checking the supporting passages. One E2 rationale was corrected. These judgments still require human review.

| Code | Primary reason | TV4 count | Share of 50 |
| --- | --- | ---: | ---: |
| E1 | Missing evidence | 2 | 4% |
| E2 | Premature stopping | 11 | 22% |
| E3 | Repeated or misdirected query | 14 | 28% |
| E4 | Reached the iteration limit | 1 | 2% |
| E5 | Reader error with sufficient evidence | 9 | 18% |
| E6 | Answer format | 6 | 12% |
| E7 | Ambiguous question or reference | 7 | 14% |

The school example illustrates a possible recovery. IterCOMP stops after repeating a school-location query. IterCOMP+ asks about Fair Oaks in its third round and adds seven sentences. One names Citrus Heights as the city on the northern boundary. The reader returns Citrus Heights. This case illustrates the mechanism without establishing which change caused the gain.

## Data and ViMQA review

- Verified 500 unique IDs per English cohort and 300 for ViMQA. MuSiQue has 282/140/78 two-/three-/four-hop questions and 2Wiki has 388/112 two-/four-hop questions. HotpotQA and ViMQA each contain only two-hop questions in this snapshot.
- All four samples match their ID manifests and use NFC. The MuSiQue and HotpotQA development and tuning sets have zero overlapping IDs. Re-running `scripts/data_stats.py` reproduced the three published English rows.
- Suggested ViMQA row for TV2 in the column order of `docs/data_stats.md` is `| vimqa | 300 | 10.0 | 34.4 | 1236 | 1.6 | 2: 300 | bridge: 300 |`. Context length uses the repository's regex counter.
- In Experimental Setup, use “up to 20 paragraphs for MuSiQue and up to 10 for the other datasets.” MuSiQue has four questions with 18 and three with 19. HotpotQA has one with two and one with four. The rounded averages in the data summary hide these exceptions.
- ViMQA has 75 answers marked `đúng` and 12 marked `không`, which confirms 87/300 (29%). Add ViMQA to `docs/data_stats.md` when TV2 updates the data summary.
- The ViMQA pilot has just 20 shared question IDs and two methods, so the preview chart is labeled as such. Validate the final six-method table against the frozen outputs before accepting the review.

## Jira completion flow

Each ticket moves through **To Do → In Progress → Done**. While it is In Progress, complete the work, attach the evidence, and finish any required review before closing it. The records below show which work can proceed in parallel.

| Ticket | Completion evidence |
| --- | --- |
| LS-21 | Merged Problem Description and verified two-hop Figure 1. The issue is Done. |
| LS-22 | Nightly evaluation summaries through the results freeze. The December 24 snapshot is linked. |
| LS-34 | All MuSiQue ablations have 500 matching scored IDs, with the ablation table in the results log. Runs in parallel with labeling. |
| LS-35 | Quantitative tables, significance, plots, and timing updated after TV2 and TV3 supply their full runs. |
| LS-36 | TV2's independent labels, agreement on 20 shared cases, and the pooled 80-case distribution. |
| LS-44 | Complete Results draft with the verified ablation, quantitative and error analyses, updated to the frozen results and reviewed. |
| LS-45 | Review of TV2's completed Data and Vietnamese Results in Overleaf. |

## Finish checks

- LS-34: run the missing MuSiQue ablations with the team's Kaggle Llama/BGE-M3 environment and verify 500 scored IDs per method.
- LS-35 and LS-44: add TV3's missing English baselines, TV2's ViMQA outputs, and the comparable 2Wiki controls. Recount context tokens with the official reader tokenizers and regenerate tables and plots from `results-frozen-2612`.
- LS-36: wait for TV2's independent labels for rows 31–80, then compute agreement over the 20 shared IDs and pool 80 unique annotations.
- LS-45: verify the final ViMQA paragraph and post review notes in the group's Overleaf project.
