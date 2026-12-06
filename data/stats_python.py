"""Ngày 5: thống kê dữ liệu Python (số mẫu, CWE, độ dài token, % hàm bị cắt ở 512).

Chạy:  python data/stats_python.py --data data/processed/python.parquet
Nếu không tải được tokenizer UniXcoder (không có mạng) thì dùng cách đếm token xấp xỉ.
"""
import argparse
import re

import pandas as pd


def make_counter():
    try:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained("microsoft/unixcoder-base")
        return (lambda c: len(tok.encode(c))), "UniXcoder tokenizer"
    except Exception as e:  # không mạng / chưa cài transformers
        pat = re.compile(r"[A-Za-z_]+|\d+|\S")
        return (lambda c: len(pat.findall(c))), f"XẤP XỈ bằng regex (lý do: {type(e).__name__})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/python.parquet")
    ap.add_argument("--md-out", default="")
    args = ap.parse_args()

    df = pd.read_parquet(args.data)
    count, how = make_counter()
    df["n_tok"] = df["code"].map(count)

    lines = []
    lines.append(f"Cách đếm token: {how}\n")
    tab = df.groupby(["split", "label"]).size().unstack(fill_value=0)
    tab["ti_le_nhan_1"] = (tab.get(1, 0) / tab.sum(axis=1)).round(4)
    lines.append("## Số mẫu theo split x nhãn\n\n" + tab.to_markdown() + "\n")
    lines.append(f"## Độ dài token\n\n- Trung vị: {df.n_tok.median():.0f}\n"
                 f"- Phân vị 95: {df.n_tok.quantile(.95):.0f}\n"
                 f"- % hàm vượt 512 token: {(df.n_tok > 512).mean() * 100:.1f}%\n")
    top = df[df.label == 1]["cwe"].value_counts().head(10)
    lines.append("## 10 CWE phổ biến nhất (nhãn 1)\n\n" + top.to_markdown() + "\n")
    n1 = int((df.label == 1).sum())
    lines.append(f"## Tổng hàm nhãn 1: {n1}\n")

    text = "\n".join(lines)
    print(text)
    if args.md_out:
        open(args.md_out, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    main()
