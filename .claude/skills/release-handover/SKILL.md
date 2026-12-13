---
name: release-handover
description: Chuẩn bị bản phát hành và bộ tài liệu bàn giao — CHANGELOG, ma trận truy vết, biên bản nghiệm thu, tag vX.Y.Z. Dùng khi người dùng nói "release", "ra bản", "bàn giao", "nghiệm thu", "chốt version phần mềm", "đóng gói gửi khách hàng".
---

# Release & handover

## Đầu vào
Version mới (hỏi người dùng nếu chưa nói; gợi ý theo SemVer từ CHANGELOG [Unreleased]).

## Các bước
1. Kiểm tra sạch: `git status` không có thay đổi dở; đang ở `main` (hoặc branch release người dùng chỉ định).
2. Chạy toàn bộ test (lệnh trong `CLAUDE.md`) **có xuất JUnit XML** (vd. `pytest --junitxml=build/junit.xml`, Maven `target/surefire-reports/`). Đỏ → dừng, báo người dùng.
3. Chạy `python3 scripts/trace.py --check`. Lỗi → dừng, liệt kê REQ thiếu test.
4. Giao agent `doc-writer`: hoàn thiện `docs/handover/*`.
5. Tạo `docs/handover/acceptance.md` từ `templates/acceptance.md`, điền bảng REQ ↔ test ↔ kết quả từ `docs/traceability.md`.
6. Đổi `## [Unreleased]` trong CHANGELOG thành `## [X.Y.Z] - YYYY-MM-DD`, thêm mục `[Unreleased]` trống ở trên.
7. Xuất bộ tài liệu phần mềm vào `releases/vX.Y.Z/` theo skill `office-docs`: Excel Thiết kế chi tiết, Định nghĩa API, Thiết kế CSDL (ERD), Unit test case, Báo cáo kết quả unit test (`--junit` từ bước 2), Message dùng chung, Cấu hình môi trường; Word Hướng dẫn build (`docs/handover/build-handbook.md`, đã rà khớp lệnh thật). Kèm bản sao bộ thiết kế mới nhất (`releases/design-v*`) nếu khách hàng cần trọn bộ. Render và xem từng file.
8. Đề xuất commit `chore(release): vX.Y.Z`. **Chỉ khi người dùng đồng ý**: commit, rồi `git tag -a vX.Y.Z -m "Release vX.Y.Z"`. Không push nếu người dùng chưa bảo.

## Checklist kết thúc
- [ ] Test xanh, `trace.py --check` qua
- [ ] CHANGELOG có mục X.Y.Z, mỗi dòng có mã REQ
- [ ] `docs/handover/` đủ 5 file
- [ ] `releases/vX.Y.Z/` có 7 file Excel (DetailDesign, APIDefinition, ERD, UnitTestCase, UnitTestReport, CommonMessage, EnvConfig) và Word BuildHandbook, đã xem bằng mắt
- [ ] Báo cáo unit test lấy từ lần chạy thật, kết luận ĐẠT
- [ ] Tag đã tạo (nếu người dùng đồng ý)
