# Người 1 – Checklist tuần 1 (theo docs/02_ke_hoach_4_tuan.md)

## Ngày 1–2
- [ ] Tạo nhánh `p1/data-python`, tạo `.venv`, `pip install -r requirements-data.txt`
- [ ] Đọc: bài báo CVEfixes, CWE Top 25, OWASP Top 10, Bandit, Semgrep, VS Code "Your First Extension"
- [ ] Tải SecurityEval, PySecDB; ghi nguồn và giấy phép vào `data/README.md`
- [ ] Nhận `CVEfixes.db` rút gọn từ Người 4; chạy `python data/inspect_cvefixes.py --db ...` và sửa `QUERY` nếu cột thiếu

## Ngày 3–4
- [ ] `python data/build_python_dataset.py --db ...`
- [ ] `python data/split_python.py` (assert không rò rỉ phải qua)
- [ ] Tối Ngày 3: giảng 15 phút về nhãn và data leakage

## Ngày 5
- [ ] `python data/stats_python.py` (cần `transformers` và mạng để có số token thật)
- [ ] `python ml/baseline_rules.py` (Semgrep: chạy trong WSL/Docker nếu cần)
- [ ] Điền `reports/week1_python.md`
- [ ] Bắt đầu plugin

## Ngày 6
- [ ] `python ml/baseline_tfidf.py`
- [ ] Plugin hello world chạy bằng F5 (xem `plugin/README.md`)
- [ ] Fine-tune thử 1 epoch trên mẫu con bằng `train.py` của Người 4
- [ ] Demo plugin 10 phút

## Ngày 7
- [ ] Họp nhóm: nối plugin với AI Service giả của Người 3, chốt quyết định tuần 2
- [ ] `git status` sạch dữ liệu/checkpoint, push nhánh, mở pull request
