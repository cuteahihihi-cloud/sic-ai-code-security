#!/usr/bin/env bash
# Chạy toàn bộ chuỗi dữ liệu Python của Người 1 (tuần 1).
# Dùng:  bash tools/run_week1_python.sh /duong/dan/CVEfixes.db
set -euo pipefail
DB="${1:?Cần đường dẫn tới CVEfixes.db}"
mkdir -p data/processed reports

python data/inspect_cvefixes.py --db "$DB"
python data/build_python_dataset.py --db "$DB" --out data/interim_python_clean.parquet
python data/split_python.py --inp data/interim_python_clean.parquet --out data/processed/python.parquet
python data/stats_python.py --data data/processed/python.parquet --md-out reports/stats_python.md
python ml/baseline_tfidf.py --data data/processed/python.parquet
# Bandit luôn chạy; Semgrep tự bỏ qua nếu chưa cài hoặc không có mạng
python ml/baseline_rules.py --data data/processed/python.parquet --limit 2000
echo "Xong. Điền số liệu vào reports/week1_python.md"
