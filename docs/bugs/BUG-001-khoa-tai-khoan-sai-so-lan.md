---
id: BUG-001
title: Tài khoản bị khoá sau 4 lần sai thay vì 5
status: fixed
severity: major
req: [REQ-001]
found_in: v0.1.0 (ví dụ mẫu — xoá khi dùng thật)
fixed_in: v0.1.1
reported_by: QA, 2026-12-13
---

# BUG-001: Tài khoản bị khoá sau 4 lần sai thay vì 5

## Hiện tượng
Nhập sai mật khẩu 4 lần thì lần thứ 5 đã báo tài khoản bị khoá, trái với REQ-001 AC3.

## Các bước tái hiện
1. Đăng nhập với mật khẩu sai 4 lần.
2. Đăng nhập lần 5 với mật khẩu đúng.

**Kết quả mong đợi:** đăng nhập thành công.
**Kết quả thực tế:** "Tài khoản đang bị khoá".

## Nguyên nhân gốc
So sánh `failedCount >= MAX - 1` thay vì `failedCount >= MAX` (lỗi lệch một).

## Cách sửa
Sửa điều kiện so sánh; thêm hằng số `MAX_FAILED_ATTEMPTS = 5`.

## Test hồi quy
`test_BUG001_dang_nhap_dung_sau_4_lan_sai_van_vao_duoc`

## Lịch sử
| Ngày | Thay đổi | Người |
|---|---|---|
| 2026-12-13 | Báo lỗi, sửa (ví dụ mẫu) | |
