# Plugin SIC Code Assistant (hello world, tuần 1)

Lệnh **SIC: Scan** gọi `GET /health` của AI Service, hiện trạng thái ở thanh dưới và
gạch chân một dòng cố định (dòng 3) bằng Diagnostics.

## Chạy thử
1. Chạy AI Service giả (từ thư mục gốc repo): `uvicorn tools.stub_ai_service:app --port 8000`
2. `cd plugin && npm install && npm run compile`
3. Mở thư mục `plugin` trong VS Code, nhấn **F5**.
4. Trong cửa sổ mới, mở một file bất kỳ, `Ctrl+Shift+P` -> **SIC: Scan**.

Đổi địa chỉ dịch vụ ở Settings: `sic.serviceUrl`.
