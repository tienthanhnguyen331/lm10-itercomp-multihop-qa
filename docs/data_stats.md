| Dataset | #mẫu | #đoạn/mẫu | #câu/mẫu | token ngữ cảnh/mẫu | #đoạn vàng/mẫu | Phân bố hop | Loại câu hỏi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| musique | 500 | 20.0 | 75.1 | 2100 | 2.6 | 2: 282, 3: 140, 4: 78 | 2hop: 282, 3hop1: 109, 4hop1: 52, 3hop2: 31 |
| 2wiki | 500 | 10.0 | 32.4 | 799 | 2.4 | 2: 388, 4: 112 | compositional: 218, comparison: 119, bridge_comparison: 112, inference: 51 |
| hotpotqa | 500 | 10.0 | 41.5 | 1160 | 2.0 | 2: 500 | bridge: 406, comparison: 94 |

*Token ngữ cảnh là ước lượng bằng regex (`TokenCounter` mặc định), không dùng tokenizer của model.*
