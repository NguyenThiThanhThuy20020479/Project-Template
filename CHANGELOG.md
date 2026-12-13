# Changelog

Định dạng theo [Keep a Changelog](https://keepachangelog.com/vi/1.1.0/), version theo [SemVer](https://semver.org/lang/vi/).
Mỗi dòng ghi mã REQ liên quan.

## [Unreleased]
### Added
- Khung dự án mẫu: quy ước, mẫu REQ/ADR/BUG, agent, skill, script truy vết.
- Bộ tài liệu Office sinh từ nguồn trong Git: Word yêu cầu tổng quan (phần chung), PPT thiết kế, Excel Thiết kế cơ bản, Thiết kế chi tiết, Unit test case, Báo cáo kết quả unit test (`scripts/office/build_xlsx.py`, skill `office-docs`, nguồn mẫu `docs/specs/`).
- CI kiểm tra tham chiếu trong nguồn Excel (`build_xlsx.py all --check`).
- Excel Danh sách message dùng chung (`docs/specs/messages.yml`), Excel Thông số cấu hình môi trường (`docs/specs/config.yml`, sinh `.env.example`), Word Hướng dẫn build (`docs/handover/build-handbook.md`).

- Skill `erd`: vẽ sơ đồ ERD (PNG/SVG) từ `docs/specs/db.yml` bằng Python thuần + Pillow — chạy trên Linux/Windows/macOS, không cần Graphviz; Excel ERD dùng chung bộ vẽ này.
- Excel **Định nghĩa API** (`build_xlsx.py api`) từ `api/openapi.yml`: quy ước chung, danh sách API, mỗi API một sheet, schema; `openapi.yml` mẫu đầy đủ với `x-id`, `x-errors`.
- Quy ước mã định danh gom về một file `docs/id-scheme.yml` (đọc bởi hook commit, CI, `trace.py`, `build_xlsx.py` qua `scripts/ids.py`); `build_xlsx.py --check` báo mã sai quy ước.
- `scripts/rename_ids.py`: đổi mã hàng loạt theo bảng ánh xạ (chạy thử / `--write`), đổi cả tên file và tên test viết liền.
- Excel **Sơ đồ màn hình** (`build_xlsx.py screen-flow`): sơ đồ chuyển màn hình vẽ tự động có ảnh thu nhỏ (`scripts/office/draw_screenflow.py`, dùng chung bộ vẽ của skill `erd`).

### Changed
- Thiết kế cơ bản bỏ sheet Danh sách API và Chuyển màn hình (đã có file riêng). Thêm màn hình mẫu SCR-002 Trang chủ.
- Message đăng nhập đổi mã MSG-E001/E002 → MSG-E101/E102 (dải 001–099 dành cho message dùng chung).
- Phần CSDL tách khỏi Thiết kế cơ bản và Thiết kế chi tiết thành Excel riêng **Thiết kế CSDL (ERD)**: sơ đồ quan hệ, danh sách bảng, khoá ngoại, mỗi bảng một sheet; nguồn `docs/specs/db.yml` thêm `fk:` và `history`.
- `md2docx.js` hỗ trợ khối lệnh, mã trong câu, danh sách đánh số, ghi chú `>`.

<!--
## [1.0.0] - YYYY-MM-DD
### Added
- Đăng nhập bằng email và mật khẩu [REQ-001]
### Changed
### Fixed
- Khoá tài khoản sau 4 lần sai thay vì 5 [BUG-001] [REQ-001]
-->
