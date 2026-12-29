# Cross-review of Data and Vietnamese results · 25 December

For TV2 and TV1, before the results freeze.

| Dataset | IDs | Context paragraphs per question |
|---|---:|---|
| musique | 500 | 18 paragraphs in 4 questions, 19 paragraphs in 3 questions, 20 paragraphs in 493 questions |
| 2wiki | 500 | 10 paragraphs in 500 questions |
| hotpotqa | 500 | 2 paragraphs in 1 questions, 4 paragraphs in 1 questions, 10 paragraphs in 498 questions |
| vimqa | 300 | 10 paragraphs in 300 questions |

In the Data paragraph, describe the maximum of 20 supplied paragraphs in MuSiQue and 10 in each of the other cohorts. The rounded means in the English data table conceal the nine shorter samples.

For docs/data_stats.md the ViMQA row has 300 questions, 10.0 paragraphs, 34.4 sentences, about 1,236 regex tokens and 1.6 gold paragraphs per question. All 300 are two-hop bridge questions. The 75 answers đúng and 12 answers không give 87/300 (29%).

The ViMQA outputs currently cover the same 20 questions for Raw and IterCOMP. F1 is 58.93 and 62.05, respectively. The full six-method, 300-question table and the written paragraph from TV2 are pending. A significance claim for the full cohort requires the paired scores on those 300 IDs.
