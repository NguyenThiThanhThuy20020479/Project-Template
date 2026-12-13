---
id: REQ-001
title: Đăng nhập bằng email và mật khẩu
status: approved
priority: must
screens: [SCR-001]
apis: [POST /auth/login]
adrs: [ADR-001]
source: Ví dụ mẫu — xoá hoặc thay bằng yêu cầu thật
---

# REQ-001: Đăng nhập bằng email và mật khẩu

## Mô tả
Là người dùng đã có tài khoản, tôi muốn đăng nhập bằng email và mật khẩu để sử dụng hệ thống.

## Tiêu chí chấp nhận (Acceptance Criteria)
- **AC1** — Given email và mật khẩu đúng, When bấm Đăng nhập, Then chuyển tới trang chủ.
- **AC2** — Given mật khẩu sai, When bấm Đăng nhập, Then hiện "Email hoặc mật khẩu không đúng".
- **AC3** — Given sai 5 lần liên tiếp, When đăng nhập lần 6, Then khoá tài khoản 15 phút.

## Ràng buộc / phi chức năng
- Mật khẩu lưu dạng băm (bcrypt).

## Câu hỏi còn mở
- (không có)

## Lịch sử
| Ngày | Thay đổi | Người |
|---|---|---|
| 2026-12-13 | Tạo mới (ví dụ mẫu) | |
