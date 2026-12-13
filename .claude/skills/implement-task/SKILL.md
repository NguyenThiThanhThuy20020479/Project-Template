---
name: implement-task
description: Thực hiện một task từ docs/plan.md đến khi sẵn sàng mở PR — tạo branch, viết test từ AC, code cho test xanh, review, ghi CHANGELOG, commit. Dùng khi người dùng nói "làm TASK-031", "code REQ-012", "bắt đầu task tiếp theo", "implement", "làm tiếp kế hoạch".
---

# Implement task

Khuôn đầu vào/đầu ra của các agent: `docs/agents-io.md`.

## Đầu vào
- Mã task (`TASK-031`) hoặc mã REQ. Chỉ có REQ → lấy task đầu tiên `todo` của REQ đó trong `docs/plan.md`.
- Người dùng nói "task tiếp theo" → task `todo` đầu tiên có mọi phụ thuộc đã `done`.

## Tiền điều kiện (không đạt → dừng, báo người dùng)
- [ ] Task có trong `docs/plan.md`, trạng thái `todo` hoặc `in-progress`.
- [ ] Mọi task phụ thuộc đã `done`.
- [ ] REQ của task ở trạng thái `approved` hoặc `in-progress`, không còn câu hỏi mở.
- [ ] `git status` sạch (không có thay đổi dở của việc khác).

## Các bước

### 1. Chuẩn bị
- Từ `main` mới nhất tạo branch ghi trong plan (`feat/REQ-012-…`). Branch đã có → chuyển sang và tiếp tục.
- Task → `in-progress` trong `docs/plan.md`; REQ đang `approved` → `in-progress`.

### 2. Viết test trước — agent `test-writer`
- Đầu vào: `req`, `ac` (theo DoD của task), `task`.
- `XONG` → sang bước 3. `CẦN NGƯỜI DÙNG` → hỏi, gọi lại. `DỪNG` → dừng skill, báo lý do.
- Kỳ vọng: test mới **đỏ**. Test nào đã xanh ngay → ghi chú (có thể AC đã được làm ở task trước).

### 3. Code — phiên chính
- Code cho các test của bước 2 xanh, bám `api/openapi.yml` và ADR liên quan.
- Chỉ làm trong phạm vi task. Phát hiện việc ngoài phạm vi → ghi vào `docs/plan.md` thành task mới, không làm luôn.
- Cần quyết định kiến trúc chưa có ADR → dừng, đề xuất gọi `architect`.
- Chạy **toàn bộ** test, phải xanh. Commit theo từng bước hợp lý: `feat(<scope>): <mô tả> [REQ-012]`.
- Hàm mới hoặc xử lý đổi so với thiết kế → cập nhật `docs/specs/detail-design/<module>.yml` (và `docs/specs/db.yml` nếu đổi bảng/cột/khoá ngoại — kèm migration) cho khớp code.
- Câu thông báo mới → thêm mã vào `docs/specs/messages.yml`, code dùng mã. Code đọc biến môi trường mới → thêm vào `docs/specs/config.yml`, chạy `build_xlsx.py env-config --env-example`.

### 4. Review — agent `reviewer`
- Đầu vào: `pham_vi: main...HEAD`, `ma: REQ-012`.
- `KHÔNG ĐẠT` → sửa mọi mục **CHẶN**, commit, gọi lại reviewer.
  Tối đa **3 vòng**; vẫn còn CHẶN → dừng, trình bày cho người dùng.
- Mục NÊN SỬA / GÓP Ý: sửa nếu nhỏ và trong phạm vi; còn lại liệt kê trong báo cáo cuối.

### 5. Tài liệu — agent `doc-writer`
- Đầu vào: `muc_dich: task-xong`.
- Kết quả: dòng CHANGELOG `[Unreleased]` có mã REQ. Commit `docs(changelog): … [REQ-012]`.

### 6. Kết thúc
- `python3 scripts/trace.py --check` phải qua; `python3 scripts/office/build_xlsx.py all --check` không có cảnh báo mới.
- Task → `done` trong `docs/plan.md`. Mọi task của REQ đã `done` → REQ `status: done`.
- Commit `docs(plan): TASK-031 done [REQ-012]`.
- Đề xuất mở PR theo `.github/pull_request_template.md`, dán 5 dòng đầu báo cáo reviewer.
  **Không push, không mở PR, không merge khi người dùng chưa đồng ý.**

## Báo cáo cuối cho người dùng
```markdown
## Kết quả TASK-031 (REQ-012)
- **Branch:** feat/REQ-012-otp · **Commit:** 4
- **Test:** 5 mới (đỏ → xanh) · toàn bộ 53/53 xanh
- **Review:** ĐẠT sau 2 vòng · còn 1 góp ý chưa làm: <…>
- **CHANGELOG:** + "Đăng nhập bằng OTP [REQ-012]"
- **Trạng thái:** TASK-031 done · REQ-012 in-progress (còn TASK-032)
- **Task mới phát sinh:** TASK-040 — <…> (hoặc "không")
- **Bước tiếp:** mở PR? / làm TASK-032?
```

## Điều kiện dừng
| Tình huống | Làm gì |
|---|---|
| Tiền điều kiện không đạt | Dừng trước khi tạo branch, nói rõ điều kiện nào |
| test-writer trả `DỪNG` | Dừng, chuyển lý do cho người dùng |
| Cần quyết định kiến trúc | Dừng, đề xuất `architect` |
| Review còn CHẶN sau 3 vòng | Dừng, trình bày các mục CHẶN và phương án |
| Test cũ đỏ không liên quan task | Dừng, đề xuất tạo BUG và chạy skill `bug-fix` |

## Checklist kết thúc
- [ ] Mọi AC trong DoD có test và test xanh; toàn bộ test xanh
- [ ] Reviewer ĐẠT (không còn CHẶN)
- [ ] Mọi commit có mã REQ
- [ ] CHANGELOG `[Unreleased]` cập nhật
- [ ] `trace.py --check` qua, `build_xlsx.py all --check` không cảnh báo mới
- [ ] Nguồn Thiết kế chi tiết và Unit test case khớp code và test
- [ ] `docs/plan.md` và trạng thái REQ cập nhật
