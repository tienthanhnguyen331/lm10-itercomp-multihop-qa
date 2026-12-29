# Paired answer changes on three English datasets

IterCOMP+ is the selected v2 configuration. Exact match (EM) compares each prediction with the accepted answers. Each dataset uses the same 500 questions for both methods. Only the reader context contributes to Ratio. The last column gives a two-sided exact McNemar p-value for paired EM, without adjustment for the three comparisons.

| Dataset | Both correct | Improved (0 to 1) | Regressed (1 to 0) | Both incorrect | Net EM (points) | p |
|---|---:|---:|---:|---:|---:|---:|
| musique | 113 | 60 | 17 | 310 | +8.60 | 8.91e-07 |
| hotpotqa | 207 | 53 | 19 | 221 | +6.80 | 7.56e-05 |
| 2wiki | 173 | 71 | 40 | 216 | +6.20 | 0.0042 |

## F1 by the original IterCOMP stopping reason

Groups are defined using the original IterCOMP trace for each ID. This exploratory comparison describes where scores changed. Group membership is observational and does not isolate the effect of any individual prompt change.

| Dataset | Original stop | Questions | IterCOMP F1 | IterCOMP+ F1 | Difference |
|---|---|---:|---:|---:|---:|
| musique | Repeated query | 255 | 29.12 | 40.76 | +11.64 |
| musique | All other stops | 245 | 45.15 | 51.74 | +6.58 |
| hotpotqa | Repeated query | 69 | 41.02 | 55.06 | +14.05 |
| hotpotqa | All other stops | 431 | 63.12 | 69.59 | +6.47 |
| 2wiki | Repeated query | 122 | 22.54 | 39.45 | +16.91 |
| 2wiki | All other stops | 378 | 58.48 | 65.59 | +7.11 |

## Cost on the same questions

| Dataset | Method | F1 | Mean reader Ratio | Mean judge + reader calls |
|---|---|---:|---:|---:|
| musique | IterCOMP | 36.98 | 0.183 | 3.21 |
| musique | IterCOMP+ | 46.14 | 0.247 | 4.75 |
| hotpotqa | IterCOMP | 60.07 | 0.138 | 2.27 |
| hotpotqa | IterCOMP+ | 67.59 | 0.234 | 4.46 |
| 2wiki | IterCOMP | 49.71 | 0.217 | 2.54 |
| 2wiki | IterCOMP+ | 59.21 | 0.396 | 4.85 |

Snapshot from saved predictions on 24 December 2026. Token counts use the provisional project counter.
