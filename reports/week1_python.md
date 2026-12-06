# Báo cáo dữ liệu Python – Tuần 1 (Người 1)

> Điền các chỗ `<...>` bằng số liệu thật sau khi chạy `bash tools/run_week1_python.sh <CVEfixes.db>`.
> Số liệu lấy từ `reports/stats_python.md`, `reports/baseline_tfidf_python.json`, `reports/baseline_rules_python.json`.

## 1. Nguồn dữ liệu
- Nguồn chính: CVEfixes (phiên bản `<...>`, giấy phép `<...>`), file rút gọn do Người 4 giao ngày `<...>`.
- Nguồn bổ sung (chỉ làm tập kiểm tra thêm, không trộn vào train): SecurityEval `<link, giấy phép>`, PySecDB `<link, giấy phép>`.

## 2. Cách gán nhãn (xấp xỉ, có nhiễu)
- Hàm trước khi sửa (`before_change = True`) → nhãn 1 (có lỗi); hàm sau khi sửa → nhãn 0 (an toàn).
- Hạn chế: một commit sửa lỗi có thể đổi cả những hàm không liên quan đến lỗ hổng, nên nhãn 1 có thể chứa hàm không thật sự dễ bị tấn công.
- Hàm không bị sửa làm nhãn 0: `<chưa làm / đã làm bằng extract_functions của Người 2>`.
- CWE: lấy một mã CWE đầu tiên của mỗi CVE (`cwe_classification`); CVE có nhiều CWE bị rút về một mã.

## 3. Quy tắc làm sạch
| Quy tắc | Giá trị |
|---|---|
| Ngôn ngữ | `file_change.programming_language = 'Python'` |
| Bỏ hàm rỗng | có |
| Số dòng tối thiểu / tối đa | 3 / 300 |
| Chuẩn hóa khi so trùng | gộp mọi khoảng trắng, md5 |
| Cùng mã khác nhãn | loại cả hai |
| Trùng mã | giữ một bản |

Số mẫu qua từng bước: thô `<...>` → sau bỏ rỗng `<...>` → sau lọc độ dài `<...>` → sau khử trùng lặp `<...>`.

## 4. Chia split
- Chia theo `project` (GroupShuffleSplit, seed 42), tỉ lệ 80/10/10. Mọi hàm của một dự án nằm cùng một tập nên cặp trước/sau khi sửa không bị tách.
- Đã kiểm tra tự động: không có `project` hay `code_hash` trùng giữa các tập.
- Lưu ý: chia theo dự án nên tỉ lệ thực tế chỉ xấp xỉ 80/10/10.

## 5. Thống kê
(Dán nội dung `reports/stats_python.md`: số mẫu split × nhãn, % hàm vượt 512 token, 10 CWE phổ biến nhất.)

## 6. Baseline
| Phương pháp | Precision | Recall | F1 | ROC-AUC | PR-AUC | Ghi chú |
|---|---|---|---|---|---|---|
| Bandit | `<>` | `<>` | `<>` | – | – | tập test `<đủ / mẫu con N>` |
| Semgrep (`p/python`) | `<>` | `<>` | `<>` | – | – | |
| Bandit + Semgrep | `<>` | `<>` | `<>` | – | – | |
| TF-IDF + Random Forest | `<>` | `<>` | `<>` | `<>` | `<>` | ngưỡng chọn trên val = `<>` |

## 7. Kết luận và quyết định
- Số hàm nhãn 1: `<...>`. Python là **đầy đủ / thử nghiệm** vì `<lý do>`.
- Rủi ro đã thấy: `<...>`.
