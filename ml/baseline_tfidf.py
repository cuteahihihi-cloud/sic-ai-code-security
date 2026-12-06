"""Ngày 6: baseline TF-IDF + Random Forest cho Python.

Ngưỡng phân loại chọn trên tập VAL (không bao giờ chọn trên test):
đặt mức Recall tối thiểu rồi tối đa hóa Precision; nếu không đạt thì lấy ngưỡng có F1 cao nhất.

Chạy:  python ml/baseline_tfidf.py --data data/processed/python.parquet
"""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (average_precision_score, confusion_matrix,
                             precision_recall_curve, precision_recall_fscore_support,
                             roc_auc_score)

SEED = 42


def pick_threshold(y, prob, min_recall=0.80) -> tuple[float, str]:
    p, r, t = precision_recall_curve(y, prob)
    p, r = p[:-1], r[:-1]                      # khớp độ dài với t
    ok = r >= min_recall
    if ok.any():
        i = np.argmax(np.where(ok, p, -1))
        return float(t[i]), f"Recall>={min_recall} và Precision lớn nhất trên val"
    f1 = 2 * p * r / np.clip(p + r, 1e-12, None)
    return float(t[int(np.argmax(f1))]), "F1 lớn nhất trên val (không đạt Recall tối thiểu)"


def metrics(y, prob, thr) -> dict:
    pred = (prob >= thr).astype(int)
    p, r, f, _ = precision_recall_fscore_support(y, pred, average="binary", zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    out = {"threshold": round(thr, 4), "precision": round(p, 4), "recall": round(r, 4),
           "f1": round(f, 4), "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}
    if len(set(y)) == 2:
        out["roc_auc"] = round(roc_auc_score(y, prob), 4)
        out["pr_auc"] = round(average_precision_score(y, prob), 4)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/python.parquet")
    ap.add_argument("--out", default="reports/baseline_tfidf_python.json")
    ap.add_argument("--min-recall", type=float, default=0.80)
    args = ap.parse_args()

    df = pd.read_parquet(args.data)
    tr, va, te = (df[df["split"] == s] for s in ("train", "val", "test"))

    vec = TfidfVectorizer(token_pattern=r"[A-Za-z_][A-Za-z0-9_]*|\S",
                          ngram_range=(1, 2), max_features=50000, lowercase=False)
    Xtr = vec.fit_transform(tr["code"])                 # chỉ fit trên train
    clf = RandomForestClassifier(n_estimators=300, class_weight="balanced",
                                 n_jobs=-1, random_state=SEED)
    clf.fit(Xtr, tr["label"])

    pva = clf.predict_proba(vec.transform(va["code"]))[:, 1]
    thr, why = pick_threshold(va["label"].values, pva, args.min_recall)
    print(f"Ngưỡng chọn trên val = {thr:.4f} ({why})")

    pte = clf.predict_proba(vec.transform(te["code"]))[:, 1]
    res = {"val": metrics(va["label"].values, pva, thr),
           "test": metrics(te["label"].values, pte, thr),
           "threshold_rule": why, "seed": SEED}
    print(json.dumps(res, indent=2))
    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print("Đã lưu", args.out)


if __name__ == "__main__":
    main()
