# Khởi tạo lịch sử thiết kế (repo chưa có DESIGN-CHANGELOG hoặc tag design-v*)

Repo này **đã có Git**, quy ước và hook — không `git init`, không thêm/bỏ remote, không tạo `.gitignore` mới
(`xem-thu/` và `~$*` đã có trong `.gitignore`).

1. Kiểm tra `git config user.name` / `user.email`. Nếu trống, hỏi người dùng muốn ghi tên gì — đừng tự đặt.
2. Tạo `docs/DESIGN-CHANGELOG.md` từ `.claude/skills/design-handoff/assets/CHANGELOG-template.md`,
   điền mục `[1.0] — <ngày>` từ những gì đã có (Thêm / Bỏ / Việc còn mở), kèm mã SCR/REQ.
3. Tạo `releases/design-v1.0_<yyyy-mm-dd>/`: bản `.md`, `.docx`, `.pptx` hậu tố `_v1.0`, và `screenshots/`.
4. Đảm bảo `CLAUDE.md` có mục `## Thiết kế` (mẫu: `.claude/skills/design-handoff/assets/CLAUDE-design-section.md`) — chèn, không ghi đè file.
5. `git add -A`, kiểm tra `git status` không có `xem-thu/`, commit `docs(design): chốt design-v1.0 — <tóm tắt>`,
   rồi `git tag -a design-v1.0 -m "Thiết kế 1.0 — <ngày>"`.
6. Báo người dùng: số file, tag, thư mục bản chốt. Không push nếu người dùng chưa bảo.

Version thiết kế (`design-vX.Y`, `docs/DESIGN-CHANGELOG.md`) tách khỏi version phần mềm (`vX.Y.Z`, `CHANGELOG.md` gốc).
