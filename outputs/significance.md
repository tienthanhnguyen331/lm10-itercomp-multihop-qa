Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/itercomp` | 500 | -2.20 | [-6.36, +1.84] | 0.2904 | không |
| `outputs/musique/single_pass` | 500 | -7.40 | [-11.62, -3.21] | 0.0012 | có |
| `outputs/musique/llmlingua2` | 500 | -15.08 | [-19.24, -10.91] | 0.0000 | có |
| `outputs/musique/longllmlingua` | 500 | -5.07 | [-9.09, -1.02] | 0.0138 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/single_pass` | 500 | -5.19 | [-7.73, -2.65] | 0.0000 | có |
| `outputs/musique/llmlingua2` | 500 | -12.87 | [-16.99, -8.70] | 0.0000 | có |
| `outputs/musique/longllmlingua` | 500 | -2.86 | [-6.93, +1.36] | 0.1826 | không |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/itercomp_plus_v2` | 500 | +9.16 | [+6.12, +12.33] | 0.0000 | có |
| `outputs/musique/itercomp_plus` | 500 | -0.48 | [-3.07, +2.20] | 0.7310 | không |
| `outputs/musique/itercomp_plus_neighbors_only` | 500 | +0.29 | [-2.28, +2.81] | 0.8046 | không |
| `outputs/musique/itercomp_plus_concat_only` | 500 | -1.73 | [-3.69, +0.21] | 0.0832 | không |
| `outputs/musique/abl_k85` | 500 | +2.46 | [-0.41, +5.36] | 0.0922 | không |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/abl_k85`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/itercomp_plus_v2` | 500 | +6.70 | [+3.31, +10.04] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/itercomp_plus_v2` | 500 | +6.96 | [+3.23, +10.57] | 0.0002 | có |
| `outputs/musique/abl_k85` | 500 | +0.26 | [-3.70, +4.17] | 0.8950 | không |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/itercomp_plus_v2` | 500 | +7.52 | [+4.48, +10.73] | 0.0000 | có |
| `outputs/hotpotqa/itercomp_plus` | 500 | +0.21 | [-1.96, +2.34] | 0.8544 | không |
| `outputs/hotpotqa/abl_k85` | 500 | +2.83 | [+0.38, +5.30] | 0.0226 | có |
| `outputs/hotpotqa/abl_k80` | 500 | +3.02 | [+0.26, +5.73] | 0.0326 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/abl_k80`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/itercomp_plus_v2` | 500 | +4.49 | [+1.58, +7.48] | 0.0028 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/itercomp_plus_v2` | 500 | +9.50 | [+5.43, +13.53] | 0.0000 | có |
| `outputs/2wiki/abl_k80` | 500 | +1.04 | [-1.92, +4.08] | 0.5008 | không |
| `outputs/2wiki/abl_k75` | 500 | +4.48 | [+0.97, +8.03] | 0.0104 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/oracle` | 500 | +16.51 | [+12.62, +20.48] | 0.0000 | có |
| `outputs/2wiki/single_pass` | 500 | -10.20 | [-14.88, -5.51] | 0.0000 | có |
| `outputs/2wiki/llmlingua2` | 500 | -14.28 | [-19.04, -9.55] | 0.0000 | có |
| `outputs/2wiki/itercomp` | 500 | -3.57 | [-8.06, +0.93] | 0.1246 | không |
| `outputs/2wiki/itercomp_plus_v2` | 500 | +5.92 | [+2.01, +9.87] | 0.0020 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/single_pass` | 500 | -6.62 | [-9.06, -4.22] | 0.0000 | có |
| `outputs/2wiki/llmlingua2` | 500 | -10.71 | [-15.55, -5.95] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/longllmlingua`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/itercomp_plus_v2` | 500 | +12.02 | [+7.89, +16.13] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/oracle` | 500 | +22.77 | [+18.80, +26.71] | 0.0000 | có |

## LS-34 · MuSiQue · 2026-12-25

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/single_pass` | 500 | -5.19 | [-7.73, -2.65] | 0.0000 | có |
| `outputs/musique/itercomp_no_judge` | 500 | +9.10 | [+5.98, +12.25] | 0.0000 | có |
| `outputs/musique/abl_sem_only` | 500 | +3.36 | [+0.29, +6.51] | 0.0328 | có |
| `outputs/musique/abl_lex_only` | 500 | -5.59 | [-8.98, -2.33] | 0.0006 | có |
| `outputs/musique/abl_k80` | 500 | +3.81 | [+0.38, +7.26] | 0.0290 | có |
| `outputs/musique/abl_k85` | 500 | +2.46 | [-0.41, +5.36] | 0.0922 | không |
| `outputs/musique/abl_k95` | 500 | -7.45 | [-10.49, -4.41] | 0.0000 | có |
| `outputs/musique/abl_iter1` | 500 | -5.23 | [-7.77, -2.70] | 0.0000 | có |
| `outputs/musique/abl_iter2` | 500 | -0.88 | [-2.33, +0.48] | 0.2214 | không |
| `outputs/musique/abl_iter3` | 500 | -0.68 | [-1.55, +0.09] | 0.0876 | không |

IterCOMP+ minus disabled answerability stop (paired F1 on 500 IDs, 10,000 resamples): +0.06 [-2.95, +3.08], p = 0.9896.

## LS-35 · 2Wiki controls & itercomp_no_judge (all 3 EN) · 2026-12-26

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/abl_k65`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/itercomp_plus_v2` | 500 | +8.76 | [+4.85, +12.75] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/abl_k70`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/itercomp_plus_v2` | 500 | +7.26 | [+3.30, +11.26] | 0.0006 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/itercomp_no_judge` | 500 | +10.09 | [+6.02, +14.17] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/itercomp_no_judge` | 500 | +8.34 | [+5.38, +11.44] | 0.0000 | có |

IterCOMP+ minus disabled answerability stop (paired F1 on 500 IDs, 10,000 resamples):
- MuSiQue: +0.06 [-2.95, +3.08], p = 0.9896 (not significant)
- 2WikiMultiHopQA: -0.59 [-3.78, +2.57], p = 0.7024 (not significant)
- HotpotQA: -0.83 [-3.07, +1.44], p = 0.4594 (not significant)

## S2.5 / LS-45 · ViMQA (300 IDs) · 2026-12-28–29

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/vimqa/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/vimqa/oracle` | 300 | +12.52 | [+8.06, +17.15] | 0.0000 | có |
| `outputs/vimqa/single_pass` | 300 | -2.61 | [-7.84, +2.67] | 0.3296 | không |
| `outputs/vimqa/llmlingua2` | 300 | -27.05 | [-32.87, -21.27] | 0.0000 | có |
| `outputs/vimqa/itercomp` | 300 | +0.49 | [-4.48, +5.51] | 0.8462 | không |
| `outputs/vimqa/itercomp_plus_v2` | 300 | +3.42 | [-1.24, +8.22] | 0.1566 | không |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/vimqa/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/vimqa/single_pass` | 300 | -3.10 | [-5.68, -0.68] | 0.0116 | có |
| `outputs/vimqa/itercomp_plus_v2` | 300 | +2.93 | [+0.18, +5.76] | 0.0364 | có |

## LS-35 · Complete English baselines (HotpotQA, 2Wiki LongLLMLingua, MuSiQue Selective-Context) · 2026-12-31

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/oracle` | 500 | +7.72 | [+4.82, +10.64] | 0.0000 | có |
| `outputs/hotpotqa/single_pass` | 500 | -10.83 | [-14.92, -6.80] | 0.0000 | có |
| `outputs/hotpotqa/llmlingua2` | 500 | -28.14 | [-32.51, -23.85] | 0.0000 | có |
| `outputs/hotpotqa/longllmlingua` | 500 | -18.05 | [-22.20, -13.82] | 0.0000 | có |
| `outputs/hotpotqa/itercomp` | 500 | -8.56 | [-12.47, -4.78] | 0.0000 | có |
| `outputs/hotpotqa/itercomp_plus_v2` | 500 | -1.04 | [-4.02, +1.95] | 0.4888 | không |
| `outputs/hotpotqa/itercomp_no_judge` | 500 | -0.21 | [-3.26, +2.82] | 0.8962 | không |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/single_pass` | 500 | -2.28 | [-3.73, -0.89] | 0.0010 | có |
| `outputs/hotpotqa/llmlingua2` | 500 | -19.59 | [-23.92, -15.10] | 0.0000 | có |
| `outputs/hotpotqa/longllmlingua` | 500 | -9.49 | [-13.43, -5.47] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/hotpotqa/longllmlingua`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/hotpotqa/itercomp_plus_v2` | 500 | +17.01 | [+13.09, +20.92] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/longllmlingua` | 500 | -21.78 | [-26.35, -17.17] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/longllmlingua` | 500 | -18.21 | [-22.84, -13.65] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/2wiki/longllmlingua`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/2wiki/itercomp_plus_v2` | 500 | +27.71 | [+23.00, +32.50] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/raw`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/selective_context` | 500 | -24.33 | [-28.20, -20.48] | 0.0000 | có |

Paired bootstrap (10000 lần), độ đo f1, gốc = `outputs/musique/itercomp`

| So với gốc | n | Chênh lệch | KTC 95% | p | Có ý nghĩa (5%)? |
| --- | --- | --- | --- | --- | --- |
| `outputs/musique/selective_context` | 500 | -22.12 | [-26.14, -18.00] | 0.0000 | có |
