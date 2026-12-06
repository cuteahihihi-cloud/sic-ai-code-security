"""Ngày 2: xem cấu trúc file CVEfixes.db và đếm số file theo ngôn ngữ.

Chạy:  python data/inspect_cvefixes.py --db /duong/dan/CVEfixes.db
"""
import argparse
import sqlite3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    args = ap.parse_args()
    con = sqlite3.connect(args.db)

    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    print("== Bảng ==")
    for t in tables:
        n = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        cols = [r[1] for r in con.execute(f'PRAGMA table_info("{t}")')]
        print(f"- {t} ({n} dòng): {', '.join(cols)}")

    need = {
        "method_change": ["method_change_id", "file_change_id", "name", "code", "before_change"],
        "file_change": ["file_change_id", "hash", "programming_language"],
        "commits": ["hash", "repo_url", "author_date"],
        "fixes": ["cve_id", "hash"],
        "cwe_classification": ["cve_id", "cwe_id"],
    }
    print("\n== Kiểm tra cột script cần ==")
    ok = True
    for t, cols in need.items():
        have = [r[1] for r in con.execute(f'PRAGMA table_info("{t}")')] if t in tables else []
        miss = [c for c in cols if c not in have]
        status = "OK" if not miss else f"THIẾU {miss}"
        ok &= not miss
        print(f"- {t}: {status}")

    if "file_change" in tables:
        print("\n== Số file theo ngôn ngữ (top 15) ==")
        for lang, n in con.execute(
            "SELECT programming_language, COUNT(*) FROM file_change "
            "GROUP BY 1 ORDER BY 2 DESC LIMIT 15"):
            print(f"{lang}: {n}")
    if not ok:
        print("\nCó cột thiếu: sửa câu SELECT trong data/build_python_dataset.py cho khớp.")


if __name__ == "__main__":
    main()
