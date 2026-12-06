"""AI Service GIẢ để thử plugin ở tuần 1 (Người 3 sẽ có bản chính thức + OpenAPI).

Chạy:  uvicorn tools.stub_ai_service:app --port 8000
"""
from fastapi import FastAPI

app = FastAPI(title="SIC stub AI Service")


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": False, "stub": True}


@app.post("/scan")
def scan():
    return {"scan_id": "demo-1"}


@app.get("/scan/{scan_id}")
def scan_result(scan_id: str):
    return {
        "scan_id": scan_id, "status": "done",
        "findings": [{
            "file": "demo.py", "function": "find_user",
            "start_line": 1, "end_line": 4, "cwe": "CWE-89", "score": 0.87,
            "source": "semgrep", "suspicious_lines": [2],
            "message": "Nối chuỗi vào câu SQL (dữ liệu giả)",
        }],
    }
