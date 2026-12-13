# ADR-001: Ghi lại quyết định kiến trúc bằng ADR

- **Trạng thái:** accepted
- **Ngày:** 2026-12-13
- **Liên quan:** REQ-001

## Bối cảnh
Dự án làm cùng Claude qua nhiều phiên; lịch sử trò chuyện không phải nơi lưu quyết định lâu dài.

## Các phương án đã xem xét
1. **Ghi trong transcript / chat** — nhanh nhưng mất khi xoá phiên, khó tìm.
2. **Wiki ngoài repo** — dễ lệch với code.
3. **ADR trong repo** — đi cùng code, có lịch sử Git.

## Quyết định
Dùng ADR trong `docs/adr/`. ADR không sửa nội dung sau khi accepted; muốn đổi thì viết ADR mới và đánh dấu ADR cũ `superseded`.

## Hệ quả
Mỗi quyết định lớn tốn thêm ~10 phút viết, đổi lại truy vết được "vì sao" về sau.
