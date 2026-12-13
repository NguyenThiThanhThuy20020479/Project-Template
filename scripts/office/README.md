# Xuất tài liệu Office

| Tài liệu | Nguồn trong Git | Lệnh xuất |
|---|---|---|
| Word — Yêu cầu tổng quan (phần chung) | `docs/requirement.md` | `node .claude/skills/design-update/scripts/md2docx.js docs/requirement.md <out>.docx` |
| PPT — Trình bày thiết kế | `docs/deck.json` + `design/screenshots/` | `node .claude/skills/design-update/scripts/build_deck.js docs/deck.json <out>.pptx` |
| Excel — Thiết kế cơ bản | `docs/specs/basic-design.yml`, REQ, `api/openapi.yml` | `python3 scripts/office/build_xlsx.py basic-design` |
| Excel — Thiết kế chi tiết | `docs/specs/detail-design/*.yml` | `python3 scripts/office/build_xlsx.py detail-design` |
| Excel — Định nghĩa API | `api/openapi.yml` | `python3 scripts/office/build_xlsx.py api` |
| Excel — Sơ đồ màn hình + ảnh `.png`/`.svg` | `docs/specs/basic-design.yml` (screens, transitions), `design/screenshots/` | `python3 scripts/office/build_xlsx.py screen-flow` (chỉ vẽ ảnh: `scripts/office/draw_screenflow.py -o x.png`) |
| Excel — Thiết kế CSDL (ERD) + ảnh `.png` sơ đồ | `docs/specs/db.yml` | `python3 scripts/office/build_xlsx.py erd` |
| Excel — Unit test case | `docs/specs/unit-test/*.yml` | `python3 scripts/office/build_xlsx.py unit-test-case` |
| Excel — Danh sách message dùng chung | `docs/specs/messages.yml` | `python3 scripts/office/build_xlsx.py common-message` |
| Excel — Thông số cấu hình môi trường | `docs/specs/config.yml` | `python3 scripts/office/build_xlsx.py env-config [--env-example]` |
| Word — Hướng dẫn build | `docs/handover/build-handbook.md` | `node .claude/skills/design-update/scripts/md2docx.js docs/handover/build-handbook.md <out>.docx --accent 1F4E78` |
| Excel — Báo cáo unit test | test case + JUnit XML (hoặc YAML kết quả) | `python3 scripts/office/build_xlsx.py unit-test-report --junit <file.xml>` |

Mặc định file Excel ghi vào `build/docs/` (không vào Git). Khi chốt version, ghi vào `releases/…` bằng `--outdir`.
`python3 scripts/office/build_xlsx.py all --check` chỉ kiểm tra tham chiếu (REQ, SCR, API, bảng, message, BUG, tên hàm test).

## Cài công cụ (một lần)

```bash
python3 -m pip install --user -r scripts/office/requirements.txt
npm install --prefix scripts/office docx pptxgenjs
```

Chạy script Node với `NODE_PATH=scripts/office/node_modules` (thư mục này đã nằm trong `.gitignore`).
Kiểm tra bằng mắt: `soffice --headless --convert-to pdf <file>` rồi mở PDF.
