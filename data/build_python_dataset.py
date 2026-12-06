"""Ngày 3: lọc hàm Python từ CVEfixes, gán nhãn, làm sạch.

Nhãn (xấp xỉ, ghi rõ trong báo cáo dữ liệu):
  hàm trước khi sửa (before_change = 'True')  -> label = 1 (có lỗi)
  hàm sau khi sửa  (before_change = 'False')  -> label = 0 (an toàn)

Chạy:
  python data/build_python_dataset.py --db CVEfixes.db --out data/interim_python_clean.parquet
"""
import argparse
import sqlite3

import pandas as pd

LANGUAGE = "Python"      # giá trị cột file_change.programming_language
MIN_LINES = 3            # bỏ hàm quá ngắn
MAX_LINES = 300          # bỏ hàm quá dài

QUERY = """
SELECT m.method_change_id AS id,
       m.name             AS func_name,
       m.code             AS code,
       m.before_change    AS before_change,
       c.repo_url         AS project,
       c.author_date      AS commit_date,
       c.hash             AS commit_hash,
       fx.cve_id          AS cve_id
FROM method_change m
JOIN file_change f ON m.file_change_id = f.file_change_id
JOIN commits c     ON f.hash = c.hash
JOIN fixes fx      ON c.hash = fx.hash
WHERE f.programming_language = ?
"""


def to_label(v) -> int:
    return 1 if str(v).strip().lower() in ("true", "1") else 0


def build(db: str) -> tuple[pd.DataFrame, dict]:
    con = sqlite3.connect(db)
    df = pd.read_sql(QUERY, con, params=(LANGUAGE,))
    log = {"raw_rows": len(df)}

    cwe = pd.read_sql("SELECT cve_id, cwe_id AS cwe FROM cwe_classification", con)
    cwe = cwe.groupby("cve_id", as_index=False).first()   # 1 mã CWE cho mỗi CVE
    df = df.merge(cwe, on="cve_id", how="left")
    con.close()

    df["label"] = df["before_change"].map(to_label)

    df = df[df["code"].notna() & (df["code"].str.strip() != "")].copy()
    log["after_drop_empty"] = len(df)

    df["n_lines"] = df["code"].str.count("\n") + 1
    df = df[(df["n_lines"] >= MIN_LINES) & (df["n_lines"] <= MAX_LINES)]
    log["after_length_filter"] = len(df)
    log["label_counts"] = df["label"].value_counts().to_dict()
    log["rules"] = {"language": LANGUAGE, "min_lines": MIN_LINES, "max_lines": MAX_LINES}
    return df, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", default="data/interim_python_clean.parquet")
    args = ap.parse_args()

    df, log = build(args.db)
    df.to_parquet(args.out, index=False)
    print("Đã lưu", args.out)
    for k, v in log.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
