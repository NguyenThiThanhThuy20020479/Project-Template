---
name: bug-fix
description: Quy trình tiếp nhận và sửa lỗi từ báo lỗi đến merge — tạo BUG-NNN, phân loại mức độ, giao agent bug-fixer, review, ghi CHANGELOG, hotfix nếu khẩn cấp. Dùng khi người dùng báo lỗi, dán log/stack trace, gửi ảnh lỗi, hoặc nói "bị lỗi", "fix bug", "sửa lỗi", "hotfix", "khách báo lỗi", "test đỏ".
---

# Bug fix

## Đầu vào
Báo lỗi (mô tả, log, stack trace, ảnh chụp, môi trường, version).

## Các bước
1. **Tiếp nhận**: tìm trong `docs/bugs/` xem lỗi đã được báo chưa (Grep theo từ khoá/hiện tượng). Trùng → ghi thêm vào file cũ, hoặc tạo mới với `status: duplicate`.
2. **Tạo `docs/bugs/BUG-NNN-slug.md`** theo `_TEMPLATE.md`: mã tiếp theo, hiện tượng, bước tái hiện, `found_in`, REQ bị ảnh hưởng. Thiếu thông tin để tái hiện → hỏi người dùng **một lần**, gom mọi câu hỏi.
3. **Phân loại mức độ** và đề xuất cho người dùng xác nhận:
   - `critical` (mất dữ liệu, sập hệ thống, lỗ hổng bảo mật trên production) → **hotfix**: branch `hotfix/BUG-NNN-…` từ tag đang chạy (vd `v1.0.0`).
   - `major` / `minor` / `trivial` → branch `fix/BUG-NNN-…` từ `main`.
4. **Sửa**: giao agent `bug-fixer`. Nếu nó báo không tái hiện được → quay lại bước 2 hỏi thêm thông tin, không đoán.
5. **Review**: agent `reviewer` (hoặc `/code-review`) trên diff. Kiểm tra thêm: có test hồi quy đỏ-trước-xanh-sau, sửa đúng nguyên nhân gốc chứ không che triệu chứng.
6. **Truy vết**: `python3 scripts/trace.py --check` (BUG `fixed` phải có test hồi quy).
7. **Đóng**: đề xuất mở PR. Hotfix: sau khi người dùng đồng ý merge và tag bản vá (`v1.0.1`), nhắc merge ngược hotfix vào `main` để lỗi không quay lại.

## Lỗi do yêu cầu sai, không phải code sai?
Nếu code làm đúng REQ nhưng REQ mô tả sai ý khách hàng → đây là **yêu cầu thay đổi**, không phải bug: đóng BUG với `status: wontfix`, ghi lý do, chuyển sang skill `requirement-intake`.

## Checklist kết thúc
- [ ] File BUG có nguyên nhân gốc, cách sửa, tên test hồi quy, `status: fixed`, `fixed_in`
- [ ] Test hồi quy đỏ trước khi sửa, xanh sau khi sửa; toàn bộ test xanh
- [ ] CHANGELOG `[Unreleased] ### Fixed` có dòng `[BUG-NNN]`
- [ ] Commit `fix(...): ... [BUG-NNN]`
- [ ] Hotfix: đã nhắc merge ngược vào `main`
