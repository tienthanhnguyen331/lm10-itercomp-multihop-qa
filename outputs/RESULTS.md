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

Số đối chiếu từ bài báo (F1 / Ratio): IterCOMP 27.36/0.14 (MuSiQue), 39.69/0.37 (2Wiki), 51.78/0.19 (HotpotQA);
Raw 19.92 / 36.75 / 43.63.

## Ablation (MuSiQue)

| Ngày | Người | Cấu hình (tag) | EM | F1 | Ratio | Số vòng TB |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Tiếng Việt (ViMQA hoặc phương án B)

| Ngày | Người | Method | n | EM | F1 | Ratio | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |
