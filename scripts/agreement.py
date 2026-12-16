"""Độ đồng thuận giữa 2 người gán nhãn lỗi (percent agreement + Cohen's kappa).  Owner: TV4.

  python scripts/agreement.py outputs/musique/itercomp/errors_TV4.csv outputs/musique/itercomp/errors_TV2.csv

Chỉ so các mẫu (ghép theo id) mà CẢ HAI người đã điền error_code. Đọc kappa: < 0.4 yếu, 0.4–0.6 vừa,
0.6–0.8 tốt, > 0.8 rất tốt. Cũng in bảng tỉ lệ từng mã lỗi trên toàn bộ mẫu đã gán của cả hai file.
"""
import argparse
import csv
from collections import Counter

import _bootstrap  # noqa: F401  (in tiếng Việt an toàn trên Windows)


def read_labels(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {r["id"]: r["error_code"].strip().upper() for r in csv.DictReader(f) if r.get("error_code", "").strip()}


def cohen_kappa(a, b):
    """a, b: hai list nhãn cùng độ dài. Trả (percent_agreement, kappa)."""
    n = len(a)
    if n == 0:
        return None, None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    kappa = 1.0 if pe == 1 else (po - pe) / (1 - pe)
    return po, kappa


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file_a")
    ap.add_argument("file_b")
    args = ap.parse_args()

    la, lb = read_labels(args.file_a), read_labels(args.file_b)
    common = sorted(set(la) & set(lb))
    po, kappa = cohen_kappa([la[i] for i in common], [lb[i] for i in common])
    if po is None:
        print("Chưa có mẫu nào cả hai người cùng gán.")
    else:
        print(f"Mẫu chồng: {len(common)} | đồng ý: {100 * po:.1f}% | Cohen's kappa: {kappa:.3f}")
        diff = [i for i in common if la[i] != lb[i]]
        if diff:
            print("Bất đồng (đưa ra review):", ", ".join(f"{i}: {la[i]} vs {lb[i]}" for i in diff))

    merged = dict(lb)
    merged.update(la)  # mẫu chồng lấy nhãn của file thứ nhất (người chịu trách nhiệm A)
    total = Counter(merged.values())
    n = sum(total.values())
    print(f"\nTỉ lệ lỗi trên {n} mẫu đã gán:")
    for code, c in sorted(total.items()):
        print(f"  {code}: {c} ({100 * c / n:.1f}%)")


if __name__ == "__main__":
    main()
