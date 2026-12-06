"""Ngày 4: khử trùng lặp rồi chia train/val/test theo dự án (không chia ngẫu nhiên).

Thứ tự bắt buộc: khử trùng lặp TRƯỚC, chia split SAU.

Chạy:
  python data/split_python.py --inp data/interim_python_clean.parquet \
                              --out data/processed/python.parquet
"""
import argparse
import hashlib
import os
import re

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

SEED = 42
COLS = ["id", "language", "code", "label", "cwe", "cve_id", "project",
        "commit_date", "source", "split", "code_hash"]


def normalize(code: str) -> str:
    return re.sub(r"\s+", " ", code).strip()


def code_hash(code: str) -> str:
    return hashlib.md5(normalize(code).encode("utf-8")).hexdigest()


def dedup(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    df["code_hash"] = df["code"].map(code_hash)
    n0 = len(df)
    nlab = df.groupby("code_hash")["label"].nunique()
    ambiguous = set(nlab[nlab > 1].index)           # cùng mã, khác nhãn -> loại cả hai
    df = df[~df["code_hash"].isin(ambiguous)]
    n1 = len(df)
    df = df.drop_duplicates("code_hash")
    return df, {"before": n0, "removed_ambiguous": n0 - n1,
                "removed_duplicates": n1 - len(df), "after": len(df)}


def split(df: pd.DataFrame) -> pd.DataFrame:
    """80/10/10 theo project: mọi hàm của một dự án nằm cùng một tập."""
    g1 = GroupShuffleSplit(n_splits=1, train_size=0.8, random_state=SEED)
    tr_i, rest_i = next(g1.split(df, groups=df["project"]))
    train, rest = df.iloc[tr_i], df.iloc[rest_i]
    g2 = GroupShuffleSplit(n_splits=1, train_size=0.5, random_state=SEED)
    va_i, te_i = next(g2.split(rest, groups=rest["project"]))
    val, test = rest.iloc[va_i], rest.iloc[te_i]
    return pd.concat([train.assign(split="train"),
                      val.assign(split="val"),
                      test.assign(split="test")])


def check_no_leakage(df: pd.DataFrame) -> None:
    parts = {s: df[df["split"] == s] for s in ("train", "val", "test")}
    pairs = [("train", "val"), ("train", "test"), ("val", "test")]
    for a, b in pairs:
        assert not set(parts[a]["project"]) & set(parts[b]["project"]), f"project trùng {a}/{b}"
        assert not set(parts[a]["code_hash"]) & set(parts[b]["code_hash"]), f"code trùng {a}/{b}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inp", default="data/interim_python_clean.parquet")
    ap.add_argument("--out", default="data/processed/python.parquet")
    args = ap.parse_args()

    df = pd.read_parquet(args.inp)
    df, dlog = dedup(df)
    print("Khử trùng lặp:", dlog)

    out = split(df)
    out["language"] = "python"
    out["source"] = "cvefixes"
    check_no_leakage(out)

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    out[COLS].to_parquet(args.out, index=False)
    print("Đã lưu", args.out)
    print(out.groupby(["split", "label"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
