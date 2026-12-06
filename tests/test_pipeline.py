import json
import pathlib
import subprocess
import sys

import pandas as pd
import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "data"))

import make_synthetic_db  # noqa: E402
import build_python_dataset as bpd  # noqa: E402
import split_python as sp  # noqa: E402


@pytest.fixture(scope="module")
def db(tmp_path_factory):
    p = tmp_path_factory.mktemp("d") / "fake.db"
    make_synthetic_db.make(str(p))
    return str(p)


@pytest.fixture(scope="module")
def processed(db, tmp_path_factory):
    d = tmp_path_factory.mktemp("o")
    df, _ = bpd.build(db)
    interim = d / "interim.parquet"
    df.to_parquet(interim)
    out = d / "python.parquet"
    subprocess.run([sys.executable, str(ROOT / "data/split_python.py"),
                    "--inp", str(interim), "--out", str(out)], check=True)
    return out


def test_only_python_and_filters(db):
    df, log = bpd.build(db)
    assert not df["code"].str.contains("void x").any()          # Java bị loại
    assert (df["n_lines"] >= bpd.MIN_LINES).all()                # hàm quá ngắn bị loại
    assert set(df["label"]) == {0, 1}
    assert log["after_length_filter"] < log["raw_rows"]


def test_label_mapping():
    assert bpd.to_label("True") == 1 and bpd.to_label("False") == 0


def test_dedup_removes_ambiguous():
    df = pd.DataFrame({"code": ["def a():\n  x=1\n  return x", "def a():\n    x=1\n    return x", "def b():\n  y\n  z"],
                       "label": [1, 0, 1]})
    out, log = sp.dedup(df)
    assert log["removed_ambiguous"] == 2 and len(out) == 1


def test_split_no_leakage(processed):
    df = pd.read_parquet(processed)
    sp.check_no_leakage(df)
    assert set(df["split"]) == {"train", "val", "test"}
    assert list(df.columns) == sp.COLS


def test_pair_stays_together(processed):
    df = pd.read_parquet(processed)
    per = df.groupby("project")["split"].nunique()
    assert (per == 1).all()


def test_tfidf_baseline_runs(processed, tmp_path):
    out = tmp_path / "t.json"
    subprocess.run([sys.executable, str(ROOT / "ml/baseline_tfidf.py"),
                    "--data", str(processed), "--out", str(out)], check=True)
    res = json.loads(out.read_text())
    assert "test" in res and 0 <= res["test"]["f1"] <= 1


def test_bandit_baseline_runs(processed, tmp_path):
    out = tmp_path / "r.json"
    subprocess.run([sys.executable, str(ROOT / "ml/baseline_rules.py"),
                    "--data", str(processed), "--skip-semgrep", "--out", str(out)], check=True)
    assert "Bandit" in json.loads(out.read_text())
