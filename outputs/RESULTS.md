# Nhật ký kết quả

Mỗi lần chạy xong (đủ 500 mẫu, hoặc 300 với ViMQA) thêm 1 dòng. Bảng tổng hợp tự động: `python scripts/evaluate.py --by-hops`
(ghi ra `outputs/summary.md`). EM, F1 theo thang 0–100; Ratio = token nén / token gốc.

## Bảng chính (MuSiQue / 2Wiki / HotpotQA)

| Ngày | Người | Dataset | Method (tag) | n | EM | F1 | Ratio | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 18/12 | TV1 | MuSiQue | itercomp | 500 | 26.00 | 36.98 | 0.183 | Judge theo bài báo (D15); vòng TB 2.21; Kaggle T4 x2, 1.5 giây/câu |
| 19/12 | TV3 | musique | raw | 500 | 29.00 | 39.18 | 1.000 | workers=16, wall 2.38 s/q |
| 19/12 | TV3 | musique | oracle | 500 | 51.60 | 61.95 | 0.137 | workers=16, wall 0.23 s/q |
| 19/12 | TV3 | musique | single_pass | 500 | 22.60 | 31.78 | 0.132 | workers=16, wall 0.77 s/q |
| 19/12 | TV3 | musique | llmlingua2 | 500 | 15.20 | 24.10 | 0.181 | rate=0.35 (D17), workers=16, wall 4.53 s/q |
| 19/12 | TV3 | musique | longllmlingua | 500 | 23.20 | 34.12 | 0.197 | rate=0.20 (D17), pha 1 wall 6.15 s/q, pha 2 read_compressed 2m47s (0.33 s/q, workers=16) |
| 20/12 | TV1 | 2wiki | itercomp | 500 | 42.60 | 49.71 | 0.217 | k = 85; vòng TB 1.54; 0.77 giây/câu |
| 20/12 | TV1 | hotpotqa | itercomp | 500 | 45.20 | 60.07 | 0.138 | vòng TB 1.27; 0.69 giây/câu |
| 23/12 | TV1 | musique | itercomp_plus_v2 | 500 | 34.60 | 46.14 | 0.247 | IterCOMP+ (D21); vòng TB 3.75; 4.75 lời gọi LLM; 3.14 giây/câu |
| 23/12 | TV1 | hotpotqa | itercomp_plus_v2 | 500 | 52.00 | 67.59 | 0.234 | IterCOMP+ (D21); vòng TB 3.46; 4.46 lời gọi LLM; 2.01 giây/câu |
| 23/12 | TV1 | 2wiki | itercomp_plus_v2 | 500 | 48.80 | 59.21 | 0.396 | IterCOMP+ (D21), k = 85; vòng TB 3.85; 4.85 lời gọi LLM; 2.21 giây/câu |

Số đối chiếu từ bài báo (F1 / Ratio): IterCOMP 27.36/0.14 (MuSiQue), 39.69/0.37 (2Wiki), 51.78/0.19 (HotpotQA);
Raw 19.92 / 36.75 / 43.63.

## Ablation (MuSiQue)

| Ngày | Người | Cấu hình (tag) | EM | F1 | Ratio | Số vòng TB |
| --- | --- | --- | --- | --- | --- | --- |
| 22/12 | TV1 | abl_k85 | 28.60 | 39.44 | 0.258 | 2.14 |
| 21/12 | TV1 | itercomp_plus (bản thử đầu: câu lân cận + nối câu hỏi) | 26.20 | 36.49 | 0.221 | 1.93 |
| 22/12 | TV1 | itercomp_plus_neighbors_only | 27.00 | 37.27 | 0.262 | 2.16 |
| 22/12 | TV1 | itercomp_plus_concat_only | 25.00 | 35.25 | 0.151 | 1.96 |

## Mốc IterCOMP theo k và bản thử đầu trên HotpotQA, 2Wiki (D20–D22)

| Ngày | Người | Dataset | Cấu hình (tag) | EM | F1 | Ratio | Số vòng TB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 23/12 | TV1 | hotpotqa | abl_k85 | 48.60 | 62.91 | 0.198 | 1.27 |
| 23/12 | TV1 | hotpotqa | abl_k80 | 47.20 | 63.09 | 0.252 | 1.24 |
| 22/12 | TV1 | hotpotqa | itercomp_plus (bản thử đầu) | 46.20 | 60.29 | 0.200 | 1.23 |
| 23/12 | TV1 | 2wiki | abl_k80 | 42.60 | 50.75 | 0.267 | 1.53 |
| 23/12 | TV1 | 2wiki | abl_k75 | 46.20 | 54.19 | 0.321 | 1.55 |

## Tiếng Việt (ViMQA hoặc phương án B)

| Ngày | Người | Method | n | EM | F1 | Ratio | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28/12 | TV2 | raw | 300 | 44.33 | 60.42 | 1.000 | workers=16 |
| 28/12 | TV2 | oracle | 300 | 53.33 | 72.94 | 0.182 | workers=16 |
| 28/12 | TV2 | single_pass | 300 | 40.33 | 57.81 | 0.129 | workers=16 |
| 28/12 | TV2 | llmlingua2 | 300 | 23.33 | 33.37 | 0.162 | rate=0.30; workers=16 |
| 28/12 | TV2 | itercomp | 300 | 43.00 | 60.91 | 0.141 | workers=16 |
| 28/12 | TV2 | itercomp_plus_v2 | 300 | 44.67 | 63.84 | 0.176 | workers=16; D21 |
