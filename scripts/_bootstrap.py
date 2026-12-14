"""Cho phép chạy `python scripts/xxx.py` từ bất kỳ đâu mà không cần `pip install -e .`."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
os.chdir(ROOT)  # mọi đường dẫn trong configs/ là tương đối với thư mục gốc dự án
