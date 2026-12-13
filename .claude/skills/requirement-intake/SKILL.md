---
name: requirement-intake
description: Biến yêu cầu thô thành các file REQ-NNN có tiêu chí chấp nhận, rồi đưa người dùng duyệt. Dùng khi người dùng gửi yêu cầu mới, email/biên bản họp của khách hàng, hoặc nói "thêm yêu cầu", "khách muốn thêm tính năng", "viết requirement", "phân tích yêu cầu", "yêu cầu thay đổi".
---

# Requirement intake

## Đầu vào
Yêu cầu thô (văn bản, file đính kèm, mô tả miệng).

## Các bước
1. Đọc `docs/conventions.md`, `docs/requirements/_TEMPLATE.md`, danh sách REQ hiện có.
2. Giao cho agent `requirement-analyst` tách thành các REQ `draft`.
3. Gom "Câu hỏi còn mở" của mọi REQ thành **một** danh sách, hỏi người dùng một lần.
4. Điền câu trả lời vào REQ. REQ nào hết câu hỏi mở và người dùng đồng ý → đổi `status: approved`.
5. Nếu REQ có giao diện: gắn/tạo mã `SCR-NNN` và gợi ý chạy skill `design-handoff` (chưa có thiết kế) hoặc `design-update` (thiết kế đã có, cần cập nhật `docs/requirement.md` và màn hình).
6. Chạy `python3 scripts/trace.py` để cập nhật ma trận.

## Đầu ra
- File `docs/requirements/REQ-NNN-*.md`.
- `docs/traceability.md` đã cập nhật.

## Checklist kết thúc
- [ ] Mỗi REQ có ≥ 2 AC Given/When/Then
- [ ] Không còn REQ `approved` nào có câu hỏi mở
- [ ] Không có mã REQ trùng hoặc bị dùng lại
- [ ] Đã đề xuất commit: `docs(req): thêm REQ-NNN..REQ-MMM`
