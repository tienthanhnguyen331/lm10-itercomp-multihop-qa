"""Cho phép chạy `python scripts/xxx.py` từ bất kỳ đâu mà không cần `pip install -e .`."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
os.chdir(ROOT)  # mọi đường dẫn trong configs/ là tương đối với thư mục gốc dự án

# Windows: khi output đi vào pipe/file (pytest, `> log.txt`), Python mặc định dùng cp1252 và
# print tiếng Việt sẽ lỗi UnicodeEncodeError. Ép UTF-8; console và Linux vốn đã là UTF-8 nên không đổi gì.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure") and (_s.encoding or "").lower().replace("-", "") != "utf8":
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
