import pathlib, sys
from fastapi.testclient import TestClient
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tools.stub_ai_service import app

def test_health():
    r = TestClient(app).get("/health")
    assert r.status_code == 200 and r.json()["status"] == "ok"

def test_scan_fields():
    f = TestClient(app).get("/scan/x").json()["findings"][0]
    for k in ("file", "function", "start_line", "end_line", "cwe", "score", "source", "suspicious_lines", "message"):
        assert k in f
