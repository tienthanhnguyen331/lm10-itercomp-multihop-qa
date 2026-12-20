# Nhật ký kết quả

Mỗi lần chạy xong (đủ 500 mẫu, hoặc 300 với ViMQA) thêm 1 dòng. Bảng tổng hợp tự động: `python scripts/evaluate.py --by-hops`
(ghi ra `outputs/summary.md`). EM, F1 theo thang 0–100; Ratio = token nén / token gốc.

## Bảng chính (MuSiQue / 2Wiki / HotpotQA)

| Ngày | Người | Dataset | Method (tag) | n | EM | F1 | Ratio | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 18/12 | TV1 | MuSiQue | itercomp | 500 | 26.00 | 36.98 | 0.183 | Judge theo bài báo (D15); vòng TB 2.21; Kaggle T4 x2, 1.5 giây/câu |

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
