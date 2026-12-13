# docs/specs — Nguồn của các file Excel

File Excel **không sửa tay**: sửa YAML ở đây rồi xuất lại (`scripts/office/build_xlsx.py`, skill `office-docs`).

| File / thư mục | Xuất ra | Ai cập nhật |
|---|---|---|
| `_meta.yml` | Trang bìa mọi file (dự án, khách hàng, người lập/kiểm tra/duyệt) | Người dùng, một lần |
| `basic-design.yml` | Thiết kế cơ bản (màn hình, item, sự kiện) và Sơ đồ màn hình (`transitions`, `group`, `entry`), message | design-handoff, design-update |
| `db.yml` | Thiết kế CSDL (ERD): sơ đồ, bảng, khoá ngoại (`fk:` trên cột), index. Các tài liệu khác chỉ ghi tên bảng | architect |
| `detail-design/<module>.yml` | Thiết kế chi tiết: module `MOD-*`, hàm `FN-*` | architect, implement-task, bug-fixer |
| `unit-test/<module>.yml` | Unit test case: `UT-*`, mỗi case trỏ tới đúng tên hàm test | test-writer, bug-fixer |
| `messages.yml` | Danh sách message dùng chung (màn hình và API chỉ ghi mã) | design-handoff, design-update, architect |
| `config.yml` | Thông số cấu hình môi trường + sinh `.env.example` | architect, implement-task |
| `unit-test/results-*.yml` | Báo cáo unit test khi không có JUnit XML (mẫu: `results.example.yml`) | Người chạy test |

Định nghĩa API: nguồn ở `api/openapi.yml` (chuẩn OpenAPI 3 + `x-id`, `x-req`, `x-errors`).

Ngoài ra script tự lấy: danh sách chức năng từ `docs/requirements/REQ-*.md`, danh sách API từ `api/openapi.yml`, lỗi từ `docs/bugs/BUG-*.md`, ảnh `design/screenshots/SCR-*.png`.

Giá trị YAML chứa `: ` hoặc bắt đầu bằng `{` `[` thì đặt trong ngoặc kép.

```bash
python3 scripts/office/build_xlsx.py all --check            # chỉ kiểm tra tham chiếu
python3 scripts/office/build_xlsx.py all                    # xuất vào build/docs/
python3 scripts/office/build_xlsx.py unit-test-report --junit "target/surefire-reports/*.xml"
```
