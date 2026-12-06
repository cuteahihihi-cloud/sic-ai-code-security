# Dữ liệu

Dữ liệu KHÔNG nằm trong Git. Nơi lưu:
- Dữ liệu rút gọn và đã xử lý: <link Drive hoặc Kaggle Dataset>
- Checkpoint mô hình: <link>

## Nguồn
- CVEfixes (nguồn chính): <link>, giấy phép: <ghi sau khi kiểm tra>
- Nguồn bổ sung: <ghi khi tìm được>

## Lược đồ chung
id, language, code, label (1=có lỗi, 0=an toàn), cwe, cve_id,
project, commit_date, source, split

## Cách tái tạo
1. Tải file rút gọn về `data/raw/`
2. Chạy <script> để tạo `data/processed/`
(Bổ sung khi có script)

## Python (Người 1, tuần 1)
Chạy toàn bộ: `bash tools/run_week1_python.sh /duong/dan/CVEfixes.db`

| Bước | Script | Ra |
|---|---|---|
| Xem cấu trúc DB | `data/inspect_cvefixes.py` | in ra màn hình |
| Lọc, gán nhãn, làm sạch | `data/build_python_dataset.py` | `data/interim_python_clean.parquet` |
| Khử trùng lặp, chia split | `data/split_python.py` | `data/processed/python.parquet` |
| Thống kê | `data/stats_python.py` | `reports/stats_python.md` |
| Baseline | `ml/baseline_rules.py`, `ml/baseline_tfidf.py` | `reports/*.json` |

Kiểm thử bằng DB giả: `python -m pytest tests -q`.
