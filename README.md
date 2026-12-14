# LM10 – Prompt Compression cho Multi-hop Question Answering

Đồ án cuối kỳ NLP. Nhóm tái cài đặt **IterCOMP** ([Yun & Kim, ACL 2026](https://aclanthology.org/2026.acl-long.1559/)) —
nén prompt lặp, không cần huấn luyện — so sánh với các baseline trên MuSiQue, 2WikiMultiHopQA, HotpotQA,
mở rộng sang tiếng Việt (ViMQA) và đề xuất biến thể **IterCOMP+**.

- Yêu cầu đồ án: `LM-code_requirements.pdf`
- Kế hoạch & phân công chi tiết (GRPI, RACI, 5 thành phần giao việc, timeline): https://claude.ai/artifact/NBfA5quejmTeVxSZu66txX
  (TV1 chia sẻ link cho cả nhóm)

## Cấu trúc thư mục & người sở hữu

```
DACK-NLP/
├── configs/default.yaml              TV1  cấu hình chung: model, λ, k, số vòng, các phương pháp
├── prompts/                          TV1 (answerability_*) · TV3 (reader_*) · TV2 (bản _vi)
├── src/lm10/
│   ├── data/   schema.py loaders.py  TV2  chuẩn hoá HotpotQA / 2Wiki / MuSiQue / ViMQA về 1 schema
│   ├── compressors/
│   │   ├── base.py                   TV1  giao diện Compressor + render_context
│   │   ├── scorer.py                 TV1  điểm kép bge-m3 (S_sem + S_lex), TF-IDF để debug
│   │   ├── itercomp.py               TV1  IterCOMP + cờ IterCOMP+ / ablation
│   │   ├── baselines.py              TV3  Raw, Oracle, Single-pass
│   │   └── llmlingua_wrappers.py     TV3  LLMLingua-2, LongLLMLingua
│   ├── llm.py                        TV3  client OpenAI-compatible (vLLM/Ollama/API) + cache SQLite
│   ├── reader.py                     TV3  reader dùng chung cho mọi phương pháp
│   ├── metrics.py                    TV4  EM, F1, Ratio, Evidence recall, Answer-in-context
│   └── pipeline.py                   TV1  nén → đọc → chấm → ghi kết quả (có resume)
├── scripts/
│   ├── prepare_data.py data_stats.py TV2
│   ├── run_pipeline.py               TV1  chạy 1 phương pháp × 1 dataset
│   ├── smoke_llm.py                  TV3  kiểm tra LLM server
│   └── evaluate.py error_analysis.py TV4
├── tests/                            TV4  pytest (chạy không cần GPU)
├── data/  raw/ (không commit) processed/ (commit)   TV2 — xem data/README.md
├── outputs/RESULTS.md                cả nhóm ghi kết quả từng lần chạy
├── notebooks/README.md               TV3  chạy trên Kaggle/Colab
├── docs/decisions.md  meetings/      TV1  quyết định kỹ thuật + biên bản họp
└── report/README.md                  TV2  hướng dẫn Overleaf ACL
```

## Bắt đầu nhanh (không cần GPU)

```bash
pip install -r requirements.txt        # hoặc tối thiểu: pip install numpy pyyaml tqdm openai pytest
pytest -q                              # 29 test, chạy < 1 giây

# chạy thử toàn pipeline với LLM giả + scorer TF-IDF trên 3 mẫu tự tạo
python scripts/run_pipeline.py --method itercomp --dataset tiny --set llm.type=mock --set scorer.type=tfidf
python scripts/evaluate.py
```

## Quy trình chạy thật

```bash
# 1) Dữ liệu (TV2) — tải file gốc theo data/README.md rồi:
python scripts/prepare_data.py --dataset musique  --input data/raw/musique_ans_v1.0_dev.jsonl --n 500
python scripts/prepare_data.py --dataset 2wiki    --input data/raw/2wiki/dev.json --n 500
python scripts/prepare_data.py --dataset hotpotqa --input data/raw/hotpot_dev_distractor_v1.json --n 500

# 2) LLM server (TV3) — xem notebooks/README.md, rồi kiểm tra:
python scripts/smoke_llm.py

# 3) Bảng chính (TV1: itercomp, itercomp_plus · TV3: các baseline)
for m in raw oracle single_pass llmlingua2 longllmlingua itercomp itercomp_plus; do
  python scripts/run_pipeline.py --method $m --dataset musique
done

# 4) Ablation (TV4), ví dụ
python scripts/run_pipeline.py --method itercomp --dataset musique --set methods.itercomp.lam=1.0 --tag itercomp_sem_only
python scripts/run_pipeline.py --method itercomp --dataset musique --set methods.itercomp.lam=0.0 --tag itercomp_lex_only
python scripts/run_pipeline.py --method itercomp --dataset musique --set methods.itercomp.percentile=80 --tag itercomp_k80
python scripts/run_pipeline.py --method itercomp --dataset musique --set methods.itercomp.max_iter=2 --tag itercomp_iter2
python scripts/run_pipeline.py --method itercomp_no_judge --dataset musique

# 5) Tổng hợp + phân tích lỗi (TV4)
python scripts/evaluate.py --by-hops
python scripts/error_analysis.py --pred outputs/musique/itercomp/predictions.jsonl --n 50 --annotator TV4
```

Mỗi lần chạy ghi `outputs/<dataset>/<tag>/predictions.jsonl`, `summary.json`, `config.json`.
Chạy lại cùng lệnh sẽ tiếp tục từ mẫu còn thiếu (hữu ích khi Kaggle/Colab ngắt).

## Quy ước làm việc

- Nhánh `feat/<tên-việc>`, Pull Request có 1 reviewer chéo (TV1↔TV3, TV2↔TV4), không push thẳng `main`.
- Mọi phương pháp dùng chung file `data/processed/*_dev500.jsonl` (seed 42) và cùng reader.
- Thay đổi thiết kế so với bài báo → ghi vào `docs/decisions.md`.
- Không commit API key (`.env`), `data/raw/`, cache LLM.
