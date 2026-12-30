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
| 23/12 | TV3 | 2wiki | raw | 500 | 43.00 | 53.29 | 1.000 | workers=16, wall 0.69 s/q |
| 23/12 | TV3 | 2wiki | oracle | 500 | 60.20 | 69.79 | 0.395 | workers=16, wall 0.26 s/q |
| 23/12 | TV3 | 2wiki | single_pass | 500 | 37.80 | 43.09 | 0.181 | workers=16, wall 0.38 s/q |
| 23/12 | TV3 | 2wiki | llmlingua2 | 500 | 30.60 | 39.00 | 0.207 | rate=0.40 (D24), workers=16, wall 2.37 s/q |
| 30/12 | TV3 | 2wiki | longllmlingua | 500 | 25.20 | 31.50 | 0.203 | rate=0.18 (D24), pha 1 wall 2.60 s/q, pha 2 read_compressed 1m27s (0.17 s/q, workers=16) |
| 30/12 | TV3 | hotpotqa | raw | 500 | 52.20 | 68.63 | 1.000 | workers=16, wall 0.96 s/q |
| 30/12 | TV3 | hotpotqa | oracle | 500 | 59.20 | 76.34 | 0.162 | workers=16, wall 0.15 s/q |
| 30/12 | TV3 | hotpotqa | single_pass | 500 | 43.60 | 57.79 | 0.128 | workers=16, wall 0.43 s/q |
| 30/12 | TV3 | hotpotqa | llmlingua2 | 500 | 28.80 | 40.48 | 0.137 | rate=0.30 (D24), workers=16, wall 1.95 s/q |
| 30/12 | TV3 | hotpotqa | longllmlingua | 500 | 35.20 | 50.58 | 0.144 | rate=0.12 (D24), pha 1 wall 2.73 s/q, pha 2 read_compressed 1m20s (0.16 s/q, workers=16) |
| 30/12 | TV3 | musique | selective_context | 500 | 8.60 | 14.85 | 0.197 | reduce_ratio=0.85 (D25), workers=16, wall 2.01 s/q |

Số đối chiếu từ bài báo (F1 / Ratio): IterCOMP 27.36/0.14 (MuSiQue), 39.69/0.37 (2Wiki), 51.78/0.19 (HotpotQA);
Raw 19.92 / 36.75 / 43.63.

## Ablation (MuSiQue)

### LS-34 · Kết quả kiểm tra ngày 25/12

Mỗi cấu hình dùng cùng 500 câu MuSiQue. Ratio là tỉ lệ token ngữ cảnh giữ lại cho reader, tạm tính bằng regex.

| Cấu hình | λ | k | Vòng tối đa | Kiểm tra đủ bằng chứng | EM | F1 | Ratio | Vòng TB | Lời gọi LLM/câu |
|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| `itercomp` | 0.6 | 90 | 5 | Bật | 26.00 | 36.98 | 0.183 | 2.21 | 3.21 |
| `single_pass` | 0.6 | 90 | 1 | — | 22.60 | 31.78 | 0.132 | 1.00 | 1.00 |
| `itercomp_no_judge` | 0.6 | 90 | 5 | Tắt | 36.00 | 46.08 | 0.258 | 4.36 | 4.73 |
| `abl_sem_only` | 1.0 | 90 | 5 | Bật | 30.00 | 40.34 | 0.179 | 2.12 | 3.12 |
| `abl_lex_only` | 0.0 | 90 | 5 | Bật | 22.40 | 31.39 | 0.179 | 2.17 | 3.17 |
| `abl_k80` | 0.6 | 80 | 5 | Bật | 30.20 | 40.79 | 0.329 | 2.17 | 3.17 |
| `abl_k85` | 0.6 | 85 | 5 | Bật | 28.60 | 39.44 | 0.258 | 2.14 | 3.14 |
| `abl_k95` | 0.6 | 95 | 5 | Bật | 21.60 | 29.53 | 0.098 | 2.08 | 3.08 |
| `abl_iter1` | 0.6 | 90 | 1 | Bật | 22.60 | 31.75 | 0.132 | 1.00 | 2.00 |
| `abl_iter2` | 0.6 | 90 | 2 | Bật | 25.60 | 36.10 | 0.168 | 1.63 | 2.63 |
| `abl_iter3` | 0.6 | 90 | 3 | Bật | 25.60 | 36.29 | 0.179 | 2.00 | 3.00 |
| `itercomp_plus_neighbors_only` | 0.6 | 90 | 5 | Bật | 27.00 | 37.27 | 0.262 | 2.16 | 3.16 |
| `itercomp_plus_concat_only` | 0.6 | 90 | 5 | Bật | 25.00 | 35.25 | 0.151 | 1.96 | 2.96 |
| `itercomp_plus` | 0.6 | 90 | 5 | Bật | 26.20 | 36.49 | 0.221 | 1.93 | 2.93 |
| `itercomp_plus_v2` | 0.6 | 90 | 5 | Bật | 34.60 | 46.14 | 0.247 | 3.75 | 4.75 |

Khi tắt kiểm tra đủ bằng chứng, hệ thống vẫn gọi LLM để sinh câu hỏi phụ. 313 câu đạt giới hạn 5 vòng và 187 câu dừng do lặp truy vấn. So với IterCOMP gốc, F1 tăng 9,10 điểm (KTC 95% theo cặp từ +5,98 đến +12,25), số lượt gọi tăng từ 3,21 lên 4,73 mỗi câu.

### Nhật ký các lượt chạy trước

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
| 25/12 | TV1 | 2wiki | abl_k70 | 44.60 | 51.95 | 0.373 | 1.54 |
| 25/12 | TV1 | 2wiki | abl_k65 | 42.40 | 50.45 | 0.431 | 1.56 |
| 25/12 | TV1 | 2wiki | itercomp_no_judge | 50.00 | 59.80 | 0.392 | 4.57 |
| 25/12 | TV1 | hotpotqa | itercomp_no_judge | 52.00 | 68.42 | 0.247 | 4.44 |
| 26/12 | TV1 | musique | itercomp_history | 28.80 | 38.54 | 0.198 | 2.48 |
| 26/12 | TV1 | musique | itercomp_no_judge_nohistory | 34.40 | 43.08 | 0.230 | 3.42 |
| 26/12 | TV1 | hotpotqa | itercomp_history | 46.80 | 61.79 | 0.147 | 1.41 |
| 26/12 | TV1 | hotpotqa | itercomp_no_judge_nohistory | 51.00 | 66.56 | 0.207 | 3.11 |
| 26/12 | TV1 | 2wiki | itercomp_history | 45.20 | 52.97 | 0.237 | 1.74 |
| 26/12 | TV1 | 2wiki | itercomp_no_judge_nohistory | 48.20 | 57.17 | 0.330 | 3.14 |

## Tiếng Việt (ViMQA hoặc phương án B)

| Ngày | Người | Method | n | EM | F1 | Ratio | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 28/12 | TV2 | raw | 300 | 44.33 | 60.42 | 1.000 | workers=16 |
| 28/12 | TV2 | oracle | 300 | 53.33 | 72.94 | 0.182 | workers=16 |
| 28/12 | TV2 | single_pass | 300 | 40.33 | 57.81 | 0.129 | workers=16 |
| 28/12 | TV2 | llmlingua2 | 300 | 23.33 | 33.37 | 0.162 | rate=0.30; workers=16 |
| 28/12 | TV2 | itercomp | 300 | 43.00 | 60.91 | 0.141 | workers=16 |
| 28/12 | TV2 | itercomp_plus_v2 | 300 | 44.67 | 63.84 | 0.176 | workers=16; D21 |
