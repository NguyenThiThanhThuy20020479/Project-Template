# Lịch sử thay đổi thiết kế

File này ghi version **thiết kế** (tag `design-vX.Y`). Version phần mềm ghi ở `CHANGELOG.md` gốc (tag `vX.Y.Z`).

Mỗi version ghi theo 3 nhóm: **Thêm**, **Sửa**, **Bỏ**, kèm mã `SCR-NNN`/`REQ-NNN` khi có. Bản chốt nằm trong `releases/design-vX.Y_<ngày>/` và có tag `design-vX.Y` (`git show design-vX.Y:docs/requirement.md` để xem lại).

Quy ước đánh số:
- **X.0**: đổi phạm vi lớn (thêm giai đoạn, thêm vai trò).
- **X.Y**: thêm hoặc sửa yêu cầu, thêm màn hình, đổi hành vi.
- **X.Y.Z**: sửa câu chữ, lỗi chính tả, số liệu mẫu.

## [Chưa phát hành]

- (ghi các thay đổi đang làm ở đây; khi chốt version thì đổi tiêu đề thành số version và ngày)

## [1.0] — <yyyy-mm-dd>

<Một câu: bản đầu tiên gồm gì.>

### Thêm
- <Design System: …>
- <Màn hình …: các chức năng chính>
- <Tài liệu yêu cầu, dữ liệu mẫu, CLAUDE.md>

### Bỏ
- <Những gì đã bỏ khỏi bản mẫu, nếu có>

### Việc còn mở
- <Lấy từ mục "Việc còn mở" của tài liệu yêu cầu>
