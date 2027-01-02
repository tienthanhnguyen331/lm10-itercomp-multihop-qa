# Ba lượt kiểm tra cuối (D27)

Mục đích: trả lời trước ba câu mà người chấm khó tính sẽ hỏi. Không lượt nào dùng để chỉnh phương pháp.

| Ai | Trả lời câu hỏi | Máy | Thời gian chạy ước tính |
| --- | --- | --- | --- |
| Tú | IterCOMP+ có giúp thật trên tiếng Việt không, và giúp loại câu nào? | GPU T4 x2 | khoảng 2 giờ 40 phút |
| Thành | Có phải nhóm cài IterCOMP yếu đi rồi mới hơn được không? | GPU T4 x2 | khoảng 2 giờ |
| Trí | Lặp nhiều vòng có hơn lọc một lần khi giữ cùng số token không? | GPU T4 x2 | khoảng 20 phút |
| Sang | Đếm lại token, sinh lại bảng, khoá số (làm sau cùng) | CPU | khoảng 10 phút |

Thời gian tính từ tốc độ các lượt đã chạy, chưa kể khoảng 10–15 phút cài thư viện và tải model.
Hạn: ba lượt GPU xong trong T6 01/01. Sang khoá số lúc **20h T7 02/01/2027** (D28).

## Trước khi chạy

1. **Tạo token GitHub mới.** Token cũ đặt hạn 31/12/2026 nên không đẩy kết quả được nữa. Tạo đúng loại như lần trước
   (xem `notebooks/README.md`), hạn 08/01/2027, rồi sửa Secret `GH_TOKEN`. Mỗi người dùng token của chính mình.
2. Mở `notebooks/lm10_run.ipynb` trên Kaggle như mọi lần: Accelerator **GPU T4 x2**, Internet **On**, bật hai Secret.
3. Chỉ sửa **ô 1** và **ô 7** theo phần của mình ở dưới. Ở ô 7, chỉ thay khối `COMMANDS = [...]`, giữ nguyên vòng lặp `for` bên dưới.
   Sau đó bấm **Save Version → Save & Run All** để chạy nền.
4. **Không đổi code, prompt hay cấu hình.** Mỗi lệnh chạy một lần, kết quả thế nào cũng giữ. Luật đọc đã chốt ở D27.

Ô 7 tự đẩy kết quả lên GitHub sau mỗi lệnh. Phiên bị ngắt thì mở lại và chạy y nguyên, câu nào có rồi sẽ được bỏ qua.

## Tú: ViMQA đủ 1.003 câu

Ô 1:

```python
MEMBER = "TV2"
MODEL = "qwen"
EXTRA = ["FlagEmbedding", "llmlingua"]
START_LLM = True
```

Ô 7:

```python
VI = "python scripts/run_pipeline.py --config configs/vi.yaml --dataset vimqa --workers 16 --method "
COMMANDS = [
    "python scripts/prepare_data.py --dataset vimqa --hf nguyenlab/vimqa --n 0 --output data/processed/vimqa_dev_full.jsonl --check-against data/processed/vimqa_dev300.jsonl",
    "bash scripts/push_results.sh 'TV2: ViMQA full split' data/processed/vimqa_dev_full.jsonl data/processed/vimqa_dev_full.ids.txt",
    VI + "itercomp",
    VI + "itercomp_plus_v2",
    VI + "raw",
    VI + "oracle",
    VI + "single_pass",
    VI + "itercomp --set methods.itercomp.percentile=85 --tag abl_k85",
    VI + "itercomp_no_judge",
    VI + "itercomp_history",
    VI + "itercomp_no_judge_nohistory",
    "python scripts/match_single_pass.py --config configs/vi.yaml --dataset vimqa --workers 16",
    VI + "llmlingua2 --set methods.llmlingua2.rate=0.3",
    "python scripts/fix_vimqa_hops.py",
    "python scripts/replay_cost.py --datasets vimqa --tokenizer Qwen/Qwen2.5-7B-Instruct",
    "python scripts/final_checks.py",
]
```

Kiểm tra trong log:

- Lệnh 1 in `300 mẫu ... có đủ và giống từng chữ`. Nếu báo không khớp thì dừng, nhắn Thành.
- Năm phương pháp đã có 300 câu in `đã có 300, cần chạy 703` (số có thể lệch nhẹ nếu split không đúng 1.003 câu).
- Lệnh cuối in phần **A** với kết luận A1, A2, A4.

## Thành: kiểm tra cách cài lại IterCOMP

Ô 1:

```python
MEMBER = "TV1"
MODEL = "llama"
EXTRA = ["FlagEmbedding"]
START_LLM = True
```

Ô 7:

```python
EN = "python scripts/run_pipeline.py --workers 16 --method "
COMMANDS = [EN + f"{m} --dataset {ds}" for m in ("itercomp_raw_scores", "itercomp_literal", "itercomp_plus_v2_raw_scores")
            for ds in ("musique", "2wiki", "hotpotqa")]
COMMANDS += [
    "python scripts/replay_cost.py --datasets musique 2wiki hotpotqa --tokenizer meta-llama/Llama-3.1-8B-Instruct",
    "python scripts/final_checks.py",
]
```

Kiểm tra trong log:

- Mỗi lệnh chạy in `500 mẫu, đã có 0, cần chạy 500`.
- `replay_cost.py` in `dựng lại trùng` từ 95% trở lên cho mọi lượt. Thấp hơn thì gửi log cho cả nhóm xem.
- Lệnh cuối in phần **B** và **D**.

## Trí: Single-pass ở cùng mức token

Ô 1:

```python
MEMBER = "TV3"
MODEL = "llama"
EXTRA = ["FlagEmbedding"]
START_LLM = True
```

Ô 7:

```python
COMMANDS = [f"python scripts/match_single_pass.py --dataset {ds} --workers 16" for ds in ("musique", "2wiki", "hotpotqa")]
COMMANDS += ["python scripts/final_checks.py"]
```

Kiểm tra trong log: mỗi bộ in `chọn k = ...` và mức token của Single-pass không thấp hơn IterCOMP+. Lệnh cuối in phần **C**.

### Tuỳ chọn, nếu còn quota (khoảng 1 giờ 45 phút)

LongLLMLingua mới chạy ở mức token của IterCOMP, thấp hơn IterCOMP+. Chạy thêm ở mức của IterCOMP+ thì không ai nói so sánh
thiếu công bằng. Mở phiên mới, ô 1 đặt `EXTRA = ["FlagEmbedding", "llmlingua"]` và `START_LLM = False`, ô 7:

```python
LONG = "python scripts/run_pipeline.py --method longllmlingua --no-reader --set methods.longllmlingua.device_map=auto --tag longllmlingua_matched"
COMMANDS = [
    LONG + " --dataset musique --set methods.longllmlingua.rate=0.25",
    LONG + " --dataset 2wiki --set methods.longllmlingua.rate=0.35",
    LONG + " --dataset hotpotqa --set methods.longllmlingua.rate=0.20",
    "bash scripts/start_vllm.sh llama",
    "python scripts/read_compressed.py outputs/musique/longllmlingua_matched --workers 16",
    "python scripts/read_compressed.py outputs/2wiki/longllmlingua_matched --workers 16",
    "python scripts/read_compressed.py outputs/hotpotqa/longllmlingua_matched --workers 16",
]
```

## Sang: đếm lại token và khoá số (sau khi ba bạn kia đã đẩy xong)

Phiên Kaggle Accelerator **None**. Ô 1: `MEMBER = "TV4"`, `MODEL = None`. Ô 7:

```python
COMMANDS = [
    "python scripts/recount_tokens.py --tokenizer meta-llama/Llama-3.1-8B-Instruct outputs/musique/*/predictions.jsonl outputs/2wiki/*/predictions.jsonl outputs/hotpotqa/*/predictions.jsonl",
    "python scripts/recount_tokens.py --config configs/vi.yaml --tokenizer Qwen/Qwen2.5-7B-Instruct outputs/vimqa/*/predictions.jsonl",
    "python scripts/make_tables.py",
    "python scripts/plot_tradeoff.py",
    "python scripts/final_checks.py --write",
    "python scripts/data_stats.py data/processed/musique_dev500.jsonl data/processed/2wiki_dev500.jsonl data/processed/hotpotqa_dev500.jsonl data/processed/vimqa_dev_full.jsonl",
]
```

Đối chiếu với lần đếm thử ngày 31/12 (Ratio, MuSiQue / 2Wiki / HotpotQA), lệch quá 0.002 thì báo nhóm:

| Phương pháp | Đang ghi (regex) | Tokenizer Llama 3 |
| --- | --- | --- |
| Oracle | 0.137 / 0.395 / 0.162 | 0.137 / 0.393 / 0.163 |
| Single-pass | 0.132 / 0.181 / 0.128 | 0.133 / 0.186 / 0.132 |
| Selective-Context | 0.197 | 0.224 |
| LLMLingua-2 | 0.181 / 0.207 / 0.137 | 0.227 / 0.272 / 0.177 |
| LongLLMLingua | 0.197 / 0.203 / 0.144 | 0.199 / 0.205 / 0.146 |
| IterCOMP | 0.183 / 0.217 / 0.138 | 0.185 / 0.223 / 0.142 |
| IterCOMP+ | 0.247 / 0.396 / 0.234 | 0.249 / 0.403 / 0.239 |

Xong thì `git pull` về máy, chép bảng và hình vào báo cáo rồi dò lại các con số trong phần chữ:

```
cp outputs/tables/*.tex report/tables/
cp outputs/figs/f1_at_budget.png report/figs/
python scripts/check_report_numbers.py
```

Dòng nào báo `SAI` thì sửa con số đó trong `report/sections/`. Thành gắn tag: `git tag results-final && git push origin results-final`.
