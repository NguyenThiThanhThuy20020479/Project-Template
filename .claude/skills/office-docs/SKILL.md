---
name: office-docs
description: Cập nhật nguồn và xuất bộ tài liệu Office của dự án — Word yêu cầu tổng quan (phần chung), Word hướng dẫn build, PPT thiết kế, Excel thiết kế cơ bản, thiết kế chi tiết, thiết kế CSDL (ERD), định nghĩa API, sơ đồ màn hình, unit test case, báo cáo kết quả unit test, danh sách message dùng chung, thông số cấu hình môi trường (env). Dùng khi người dùng nói "xuất tài liệu", "xuất excel", "xuất word", "basic design", "detail design", "thiết kế cơ bản", "thiết kế chi tiết", "unit test case", "test report", "báo cáo unit test", "ERD", "CSDL", "API", "định nghĩa API", "API spec", "sơ đồ màn hình", "screen flow", "chuyển màn hình", "database", "sơ đồ quan hệ", "message", "biến môi trường", "env", "config", "handbook", "hướng dẫn build", "gửi tài liệu cho khách", hoặc khi skill khác (design-handoff, design-update, release-handover) cần xuất file Office.
---

# Bộ tài liệu Office

Nguyên tắc: **file Office không phải bản gốc.** Bản gốc là văn bản trong Git (Markdown, YAML) — xem được khác biệt, gắn mã REQ/SCR/BUG, Claude sửa được. File Office được **xuất ra** từ nguồn, mỗi lần chốt version một bộ, nằm trong `releases/` và không sửa tay.

## Mười hai tài liệu

| # | Tài liệu | Nguồn | Ai cập nhật nguồn | Đi theo version |
|---|---|---|---|---|
| 1 | Word — Yêu cầu tổng quan (phần chung) | `docs/requirement.md` | design-handoff / design-update | Thiết kế `design-vX.Y` |
| 2 | PPT — Trình bày thiết kế | `docs/deck.json`, `design/screenshots/` | design-handoff / design-update | Thiết kế `design-vX.Y` |
| 3 | Excel — Thiết kế cơ bản | `docs/specs/basic-design.yml` (+ REQ, `api/openapi.yml` tự lấy) | design-handoff / design-update (màn hình), `architect` (API) | Thiết kế `design-vX.Y` |
| 4 | Excel — Thiết kế chi tiết | `docs/specs/detail-design/<module>.yml` (bảng chỉ ghi tên) | `architect` (khung), implement-task (cập nhật khi code) | Phần mềm `vX.Y.Z` |
| 5 | Excel — Unit test case | `docs/specs/unit-test/<module>.yml` | `test-writer`, `bug-fixer` (case hồi quy) | Phần mềm `vX.Y.Z` |
| 6 | Excel — Báo cáo kết quả unit test | test case + JUnit XML từ lần chạy test | release-handover / người dùng | Phần mềm `vX.Y.Z` |
| 7 | Excel — Danh sách message dùng chung | `docs/specs/messages.yml` | design-handoff / design-update (message màn hình), `architect` (lỗi API), implement-task | Thiết kế và phần mềm |
| 8 | Excel — Thông số cấu hình môi trường (env) | `docs/specs/config.yml` (sinh luôn `.env.example`) | `architect`, implement-task (thêm biến mới) | Phần mềm `vX.Y.Z` |
| 9 | Word — Hướng dẫn build hệ thống | `docs/handover/build-handbook.md` | `doc-writer`, release-handover | Phần mềm `vX.Y.Z` |
| 10 | Excel — Thiết kế CSDL (ERD): sơ đồ, danh sách bảng, quan hệ, mỗi bảng một sheet; kèm file `.png` sơ đồ | `docs/specs/db.yml` (khoá ngoại khai báo `fk:` trên cột) | `architect`, implement-task (đổi bảng) | Phần mềm `vX.Y.Z` |
| 11 | Excel — Định nghĩa API: quy ước chung (server, xác thực, định dạng lỗi), danh sách API, mỗi API một sheet (tham số, body, response, lỗi), schema | `api/openapi.yml` (OpenAPI 3 + `x-id`, `x-req`, `x-errors`) | `architect`, implement-task (đổi API) | Phần mềm `vX.Y.Z` (bản nháp đi cùng thiết kế) |
| 12 | Excel — Sơ đồ màn hình: sơ đồ chuyển màn hình có ảnh thu nhỏ, danh sách màn hình, bảng chuyển màn hình; kèm `.png`/`.svg` | `docs/specs/basic-design.yml` (`screens`, `transitions`) + `design/screenshots/` | design-handoff / design-update | Thiết kế `design-vX.Y` |

Word chỉ chứa **phần chung** (mục tiêu, phạm vi, vai trò, quy định chung, phi chức năng, Design System, thuật ngữ). Chi tiết từng màn hình nằm ở Excel Thiết kế cơ bản — không lặp lại trong Word.

Hướng dẫn lệnh và cài công cụ: `scripts/office/README.md`. Mẫu Word: `.claude/skills/design-handoff/assets/requirement-template.md`. Cách viết từng file YAML: chú thích ở đầu mỗi file mẫu trong `docs/specs/`.

## Mã dùng trong nguồn

| Mã | Ở đâu | Ví dụ |
|---|---|---|
| `SCR-NNN` | `basic-design.yml` → `screens` | SCR-001 |
| `MSG-<loại>NNN` | `messages.yml` (E lỗi, W cảnh báo, I thông tin, C xác nhận; 001–099 dùng chung, 101+ theo chức năng). Màn hình và hàm chỉ ghi mã | MSG-E101 |
| Biến môi trường | `config.yml` → `groups[].params[].key`, CHỮ_HOA | DB_URL |
| `MOD-<TÊN>` | `detail-design/<module>.yml` → `module.id` | MOD-AUTH |
| `FN-<TÊN>-NNN` | `detail-design/<module>.yml` → `functions[].id` | FN-AUTH-001 |
| `UT-<TÊN>-NNN` | `unit-test/<module>.yml` → `cases[].id` | UT-AUTH-001 |

Mỗi item ghi `req:` (và `bug:` với case hồi quy) để truy vết. Mã không dùng lại.

## Các bước

### 1. Cập nhật nguồn
Sửa YAML/Markdown cho khớp thay đổi (thiết kế, code, test). Không sửa file Office.

### 2. Kiểm tra
```bash
python3 scripts/office/build_xlsx.py all --check
python3 scripts/trace.py --check
```
Mọi cảnh báo (REQ/SCR/API/bảng/message/BUG không tồn tại, test case trỏ tới hàm test chưa có, REQ đã duyệt chưa có unit test case) → sửa nguồn, hoặc báo người dùng nếu là việc chưa làm.

### 3. Xuất (khi chốt version hoặc người dùng yêu cầu)
Thư mục đích:
- Thiết kế: `releases/design-vX.Y_<yyyy-mm-dd>/` (do `design-update/scripts/bump_version.py` tạo).
- Phần mềm: `releases/vX.Y.Z/`.
- Xem thử: `build/docs/` (mặc định, không vào Git).

```bash
# Bộ thiết kế
node .claude/skills/design-update/scripts/md2docx.js docs/requirement.md <dir>/<Tên>_vX.Y.docx
node .claude/skills/design-update/scripts/build_deck.js docs/deck.json <dir>/<Tên>_vX.Y.pptx
python3 scripts/office/build_xlsx.py basic-design --version X.Y --outdir <dir>
python3 scripts/office/build_xlsx.py common-message --version X.Y --outdir <dir>
python3 scripts/office/build_xlsx.py screen-flow    --version X.Y --outdir <dir>   # kèm .png/.svg

# Bộ phần mềm
python3 scripts/office/build_xlsx.py detail-design  --version X.Y.Z --outdir releases/vX.Y.Z
python3 scripts/office/build_xlsx.py unit-test-case --version X.Y.Z --outdir releases/vX.Y.Z
python3 scripts/office/build_xlsx.py unit-test-report --version X.Y.Z --outdir releases/vX.Y.Z --junit "<đường dẫn JUnit XML>"
python3 scripts/office/build_xlsx.py api            --version X.Y.Z --outdir releases/vX.Y.Z
python3 scripts/office/build_xlsx.py erd            --version X.Y.Z --outdir releases/vX.Y.Z   # sơ đồ vẽ bằng skill erd, kèm .png/.svg
python3 scripts/office/build_xlsx.py common-message --version X.Y.Z --outdir releases/vX.Y.Z
python3 scripts/office/build_xlsx.py env-config     --version X.Y.Z --outdir releases/vX.Y.Z
node .claude/skills/design-update/scripts/md2docx.js docs/handover/build-handbook.md releases/vX.Y.Z/<MÃ>_BuildHandbook_vX.Y.Z.docx --accent 1F4E78
```
JUnit XML: Java `target/surefire-reports/*.xml`, pytest `--junitxml=report.xml`, Jest `jest-junit`, Go `go-junit-report`. Không có → điền `docs/specs/unit-test/results-<ngày>.yml` theo `results.example.yml` và dùng `--results`.

### 4. Kiểm tra bằng mắt (bắt buộc trước khi gửi)
`soffice --headless --convert-to pdf --outdir <tạm> <file>` → `pdftoppm -r 70 -png` → xem từng trang: chữ không tràn ô, bảng không vỡ, mỗi sheet in vừa chiều ngang, trang bìa đủ thông tin. Báo người dùng đã xem những trang nào.

### 5. Commit
`docs(specs): <mô tả> [REQ-NNN]` khi sửa nguồn; file trong `releases/` commit cùng commit chốt version.

### Quy tắc riêng
- **API**: mỗi operation trong `api/openapi.yml` có `x-id: API-NNN` (không dùng lại), `x-req`, lỗi nghiệp vụ ở `x-errors` trỏ tới mã message. Màn hình gọi API ghi `api: "METHOD /path"` trong `basic-design.yml` — cột "Màn hình gọi" tự lấy từ đó.
- **Sơ đồ màn hình**: mọi chuyển màn hình ghi ở `transitions` (from, to, trigger, condition); màn hình có thể thêm `group` (tô màu) và `entry: true` (điểm bắt đầu). Ảnh thu nhỏ lấy từ `design/screenshots/SCR-NNN*.png`.
- **Message**: nội dung câu chỉ viết ở `messages.yml`; màn hình (`basic-design.yml`) và hàm (`detail-design/*.yml`) chỉ ghi mã. Mã đã phát hành không đổi nghĩa — bỏ thì `status: deprecated`.
- **Biến môi trường**: thêm/đổi/bỏ biến → sửa `config.yml`, chạy `build_xlsx.py env-config --env-example` để sinh lại `.env.example`, commit cùng code đọc biến đó. **Không ghi giá trị bí mật thật** — chỉ `<secret:tên>`.
- **Hướng dẫn build**: mọi lệnh trong `build-handbook.md` phải chạy thử được trên repo hiện tại trước khi xuất bản giao khách.

## Điều kiện dừng
- Thiếu công cụ (`openpyxl`, `pillow`, `docx`, `pptxgenjs`, LibreOffice) → hướng dẫn cài theo `scripts/office/README.md`, không tự cài vào hệ thống khi chưa hỏi.
- Báo cáo unit test mà không có kết quả chạy thật → không bịa kết quả; hỏi người dùng file JUnit hoặc cho chạy test.
- `_meta.yml` còn `<...>` khi xuất bản gửi khách → hỏi người dùng thông tin trang bìa.

## Checklist kết thúc
- [ ] `build_xlsx.py all --check` không còn cảnh báo (hoặc đã báo người dùng từng cảnh báo còn lại)
- [ ] Các file đã xuất nằm đúng thư mục version, tên có hậu tố version
- [ ] Đã render và xem từng file
- [ ] `.env.example` khớp `config.yml`, không có bí mật thật
- [ ] Không sửa file nào trong `releases/` của version cũ
