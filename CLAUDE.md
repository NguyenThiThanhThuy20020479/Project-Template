# CLAUDE.md — Hướng dẫn cho Claude trong dự án này

## Dự án
- Tên: <TÊN DỰ ÁN>
- Mục tiêu: <1–2 câu>
- Công nghệ: <vd: Java 21 + Spring Boot 3, PostgreSQL, React>
- Lệnh build: `<vd: ./mvnw package>` · Lệnh test: `<vd: ./mvnw test>`

## Nguồn sự thật
- Yêu cầu: `docs/requirements/REQ-xxx-*.md` — mỗi yêu cầu một file, có mã ID.
- Quyết định kỹ thuật: `docs/adr/ADR-xxx-*.md` — không sửa ADR cũ, viết ADR mới thay thế.
- Lỗi: `docs/bugs/BUG-NNN-*.md` — mỗi lỗi một file, có nguyên nhân gốc và test hồi quy.
- Thiết kế: `docs/requirement.md` (tổng hợp), `design/pages/SCR-NNN-*`, `design/system/`, `data/*.json` — chi tiết ở mục `## Thiết kế` (skill design-handoff chèn vào). · API: `api/openapi.yml`.
- Ma trận truy vết: `docs/traceability.md` — **không sửa tay**, chạy `python3 scripts/trace.py`.
- Quy ước mã định danh: `docs/id-scheme.yml` (hook, CI, script cùng đọc). Đổi mã → `python3 scripts/rename_ids.py` (chạy thử trước, rồi `--write`), không sửa tay từng file; đổi quy ước → ADR trước. Chi tiết: `docs/conventions.md` mục "Đổi mã định danh".
- Nguồn tài liệu Office: `docs/requirement.md` (Word phần chung), `docs/handover/build-handbook.md` (Word hướng dẫn build), `docs/specs/*.yml` (Excel Thiết kế cơ bản, Thiết kế chi tiết, Unit test case, Message dùng chung `messages.yml`, Cấu hình môi trường `config.yml`, CSDL/ERD `db.yml`, Sơ đồ màn hình `basic-design.yml → transitions`); Định nghĩa API: `api/openapi.yml`. **Không sửa file .docx/.pptx/.xlsx** — sửa nguồn rồi xuất lại bằng skill `office-docs`.

## Quy tắc bắt buộc
1. Mọi thay đổi code phải gắn với một REQ hoặc một BUG (hoặc là `chore`/`docs`/`ci`/`build`).
2. Commit theo Conventional Commits và có mã REQ/BUG: `feat(auth): đăng nhập OTP [REQ-012]`, `fix(auth): OTP hết hạn sớm [BUG-007]`.
3. Branch: `feat/REQ-012-mo-ta-ngan`, `fix/BUG-007-...`, `hotfix/BUG-007-...` (lỗi gấp trên production). Không commit thẳng vào `main`.
4. Tên test chứa mã REQ: `test_REQ012_...`; test hồi quy cho lỗi chứa mã BUG: `test_BUG007_...`.
   Sửa lỗi: **viết test tái hiện (đỏ) trước, rồi mới sửa**.
5. Quyết định quan trọng (đổi công nghệ, đổi kiến trúc, đổi thiết kế đã chốt) → viết ADR.
6. Trước khi báo xong một task: chạy test, chạy `python3 scripts/trace.py --check`, cập nhật mục `[Unreleased]` trong `CHANGELOG.md`.
7. Không tự tạo tag, không push, không merge — chỉ khi người dùng yêu cầu.
8. Hai dòng version: thiết kế `design-vX.Y` (`docs/DESIGN-CHANGELOG.md`), phần mềm `vX.Y.Z` (`CHANGELOG.md`). Không trộn.

## Agent và skill trong dự án
- Agent (`.claude/agents/`): requirement-analyst, architect, test-writer, bug-fixer, reviewer, doc-writer.
  Gọi agent phải truyền đủ đầu vào bắt buộc; agent trả báo cáo theo khuôn trong `docs/agents-io.md`.
  Kết quả `CẦN NGƯỜI DÙNG` → hỏi người dùng; `DỪNG` → báo lý do, không tự làm thay.
- Skill (`.claude/skills/`): requirement-intake → task-breakdown → implement-task (mỗi task) → release-handover; khi có lỗi: bug-fix.
- Tài liệu Office (2 Word, PPT, 9 Excel): skill `office-docs`. Vẽ sơ đồ CSDL: skill `erd` (từ `docs/specs/db.yml`). Code đổi thì cập nhật `docs/specs/detail-design/`; test mới thì thêm case vào `docs/specs/unit-test/`.
  Message mới → `messages.yml` (code chỉ dùng mã). Biến môi trường mới → `config.yml` + sinh lại `.env.example`; không ghi bí mật thật.
- Thiết kế UI: skill `design-handoff` (lần đầu → design-v1.0), `design-update` (thay đổi, chốt design-vX.Y).
  Đây là bản của dự án — **dùng hai skill này, không dùng `design-to-handoff`/`design-doc-update` cá nhân** (tag, CHANGELOG và commit khác quy ước repo).

Chi tiết quy ước: xem `docs/conventions.md`.
