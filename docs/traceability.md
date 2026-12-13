# Ma trận truy vết

> File được tạo tự động bởi `python3 scripts/trace.py` — **không sửa tay**.
> Chi tiết một mục: `python3 scripts/trace.py --req REQ-001` hoặc `--req BUG-001`.

Tổng: 1 REQ (0 done) · 1 BUG (0 đang mở) · 0 vấn đề

## Yêu cầu

| REQ | Tên | Trạng thái | Màn hình | API | ADR | Test | Bug | Commit |
|---|---|---|---|---|---|---|---|---|
| [REQ-001](requirements/REQ-001-dang-nhap.md) | Đăng nhập bằng email và mật khẩu | approved | SCR-001 | POST /auth/login | ADR-001 | ✅ 3 | 1 (0 mở) | 0 |

## Lỗi

| BUG | Tên | Mức độ | Trạng thái | REQ | Phát hiện ở | Sửa ở | Test hồi quy | Commit |
|---|---|---|---|---|---|---|---|---|
| [BUG-001](bugs/BUG-001-khoa-tai-khoan-sai-so-lan.md) | Tài khoản bị khoá sau 4 lần sai thay vì 5 | major | fixed | REQ-001 | v0.1.0 (ví dụ mẫu — xoá khi dùng thật) | v0.1.1 | ✅ 1 | 0 |
