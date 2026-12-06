"""Ngày 5: baseline quét luật (Bandit, Semgrep) trên tập test Python.

Mỗi hàm được ghi ra một file .py riêng; hàm nào bị công cụ cảnh báo coi là dự đoán 1.

Chạy:
  python ml/baseline_rules.py --data data/processed/python.parquet --limit 2000
  (bỏ --limit để chạy toàn bộ test; thêm --skip-semgrep nếu chưa cài Semgrep/không có mạng)
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import tempfile
import textwrap

import pandas as pd
from sklearn.metrics import precision_recall_fscore_support


def write_functions(test: pd.DataFrame, d: pathlib.Path) -> None:
    for r in test.itertuples():
        # hàm trong class bị thụt lề -> dedent, nếu không công cụ báo lỗi cú pháp
        (d / f"{r.id}.py").write_text(textwrap.dedent(r.code), encoding="utf-8")


def run_bandit(d: pathlib.Path, out: pathlib.Path) -> set[str]:
    if not shutil.which("bandit"):
        raise RuntimeError("Chưa cài bandit (pip install bandit)")
    subprocess.run(["bandit", "-r", str(d), "-f", "json", "-o", str(out), "-q"],
                   capture_output=True)            # exit code 1 khi có cảnh báo: bình thường
    data = json.loads(out.read_text(encoding="utf-8"))
    return {pathlib.Path(x["filename"]).stem for x in data["results"]}


def run_semgrep(d: pathlib.Path, out: pathlib.Path, config: str) -> set[str]:
    if not shutil.which("semgrep"):
        raise RuntimeError("Chưa cài semgrep (pip install semgrep, hoặc chạy trong WSL/Docker)")
    r = subprocess.run(["semgrep", "--config", config, "--json", "--output", str(out), str(d)],
                       capture_output=True, text=True)
    if not out.exists():
        raise RuntimeError(f"Semgrep lỗi: {r.stderr[-500:]}")
    data = json.loads(out.read_text(encoding="utf-8"))
    return {pathlib.Path(x["path"]).stem for x in data["results"]}


def score(test: pd.DataFrame, flagged: set[str]) -> dict:
    pred = test["id"].astype(str).isin(flagged).astype(int)
    p, r, f, _ = precision_recall_fscore_support(test["label"], pred, average="binary",
                                                 zero_division=0)
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4),
            "n_flagged": int(pred.sum()), "n_eval": len(test)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/python.parquet")
    ap.add_argument("--limit", type=int, default=0, help="chỉ lấy mẫu con của tập test")
    ap.add_argument("--semgrep-config", default="p/python")
    ap.add_argument("--skip-semgrep", action="store_true")
    ap.add_argument("--out", default="reports/baseline_rules_python.json")
    args = ap.parse_args()

    df = pd.read_parquet(args.data)
    test = df[df["split"] == "test"]
    if args.limit and len(test) > args.limit:
        test = test.sample(args.limit, random_state=42)
    print(f"Đánh giá trên {len(test)} hàm (nhãn 1: {int(test.label.sum())})")

    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "in"
        d.mkdir()
        write_functions(test, d)
        flagged = {}
        flagged["Bandit"] = run_bandit(d, pathlib.Path(tmp) / "bandit.json")
        if not args.skip_semgrep:
            try:
                flagged["Semgrep"] = run_semgrep(d, pathlib.Path(tmp) / "semgrep.json",
                                                 args.semgrep_config)
            except RuntimeError as e:
                print("BỎ QUA Semgrep:", e)
        if "Semgrep" in flagged:
            flagged["Bandit+Semgrep"] = flagged["Bandit"] | flagged["Semgrep"]

    for name, fl in flagged.items():
        results[name] = score(test, fl)
        print(name, results[name])

    pathlib.Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print("Đã lưu", args.out)


if __name__ == "__main__":
    main()
