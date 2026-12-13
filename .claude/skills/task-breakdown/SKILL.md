---
name: task-breakdown
description: Chia các REQ đã approved thành task nhỏ có thứ tự, ước lượng và tiêu chí xong, ghi vào docs/plan.md (hoặc GitHub Issues). Dùng khi người dùng nói "lập kế hoạch", "chia task", "breakdown", "bắt đầu code REQ-xxx", "sprint này làm gì".
---

# Task breakdown

## Đầu vào
Danh sách REQ `approved` (hoặc mã REQ người dùng chỉ định), ADR và `api/openapi.yml`.

## Các bước
1. Vào plan mode. Đọc REQ, ADR, cấu trúc code hiện có (dùng agent `Explore` nếu codebase lớn).
2. Nếu thiếu thiết kế kỹ thuật → giao agent `architect` trước.
3. Chia mỗi REQ thành task 0.5–2 ngày. Mỗi task có:
   - Mã `TASK-NNN`, REQ liên quan, mô tả, file/module dự kiến chạm tới
   - Phụ thuộc (task nào phải xong trước)
   - Định nghĩa xong (DoD): AC nào được đáp ứng, test nào phải xanh
   - Tên branch: `feat/REQ-NNN-slug`
4. Ghi vào `docs/plan.md` theo bảng dưới. Nếu người dùng muốn GitHub Issues: hỏi trước khi tạo (`gh issue create`), mỗi issue ghi mã REQ trong tiêu đề.
5. Trạng thái task trong `docs/plan.md`: `todo` → `in-progress` → `done` — do skill `implement-task` cập nhật.

## Mẫu `docs/plan.md`
| Task | REQ | Mô tả | Phụ thuộc | DoD | Branch | Trạng thái |
|---|---|---|---|---|---|---|
| TASK-001 | REQ-001 | API POST /auth/login | — | AC1, AC2 xanh | feat/REQ-001-login | todo |

## Bước tiếp theo
Mỗi task được thực hiện bằng skill `implement-task` ("làm TASK-001", "task tiếp theo").
