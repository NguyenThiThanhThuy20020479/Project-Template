# Version thiết kế trong dự án này

Dự án có **hai dòng version**, không trộn nhau:

| | Thiết kế (skill design-handoff / design-update) | Phần mềm (skill release-handover) |
|---|---|---|
| Gồm | `docs/requirement.md`, `design/`, `data/`, ảnh chụp, .docx/.pptx | Code, test, tài liệu bàn giao |
| Lịch sử | `docs/DESIGN-CHANGELOG.md` (Thêm / Sửa / Bỏ) | `CHANGELOG.md` ở gốc (Added / Changed / Fixed) |
| Tag | `design-vX.Y` | `vX.Y.Z` |
| Bản chốt | `releases/design-vX.Y_<yyyy-mm-dd>/` | `releases/vX.Y.Z/` |

Đánh số thiết kế: **X.0** đổi phạm vi lớn (thêm giai đoạn/vai trò); **X.Y** thêm/sửa yêu cầu, màn hình, hành vi; **X.Y.Z** sửa câu chữ, số liệu mẫu.

## Git trong repo này
- Repo đã có Git và có thể có remote GitHub (CI). Không `git init`, không thêm/bỏ remote, **không push nếu người dùng chưa bảo**.
- Hook chặn commit thiếu mã. Với thiết kế dùng kiểu `docs`, kèm mã nếu thay đổi gắn với yêu cầu:
  - Đang làm: `docs(design): lịch thi đấu lọc theo sân [REQ-014]`
  - Chốt: `docs(design): chốt design-v1.1 — <tóm tắt>`
- Kiểm tra `git config user.name` / `user.email`; nếu trống, hỏi người dùng — đừng tự đặt.

## Lần chốt đầu (design-v1.0)
1. Tạo `docs/DESIGN-CHANGELOG.md` từ `assets/CHANGELOG-template.md`, điền mục `[1.0] — <ngày>`.
2. Tạo `releases/design-v1.0_<yyyy-mm-dd>/`: `.md`, `.docx`, `.pptx` hậu tố `_v1.0`, và `screenshots/`.
3. Render kiểm tra .docx/.pptx (LibreOffice → PDF → ảnh), xem từng trang.
4. `git add -A`, kiểm tra `git status` không có `xem-thu/`, commit `docs(design): chốt design-v1.0 — <tóm tắt>`.
5. `git tag -a design-v1.0 -m "Thiết kế 1.0 — <ngày>"`.
6. Báo người dùng: số file, tag, thư mục bản chốt; nhắc sao lưu nếu repo chưa có remote.

## Trong lúc làm
- Mỗi thay đổi đáng kể → một dòng trong `[Chưa phát hành]` của `docs/DESIGN-CHANGELOG.md`, dưới Thêm / Sửa / Bỏ, viết bằng lời người dùng, kèm mã `SCR-NNN`/`REQ-NNN` khi có.
- Các lần chốt sau: skill `design-update` (script `bump_version.py` đã dùng tag `design-vX.Y`).

## Xem lại / so sánh
- Danh sách version thiết kế: `git tag -n -l 'design-v*'`.
- Khác nhau: `git diff design-v1.0 design-v1.1 -- docs/requirement.md design/` — tóm tắt bằng lời, đừng dán diff.
- Xem bản cũ: `git show design-v1.0:docs/requirement.md`, hoặc file trong `releases/design-v1.0_…/`.
