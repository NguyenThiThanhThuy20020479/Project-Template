# Project template — làm dự án phần mềm cùng Claude, từ thiết kế đến bàn giao

Khung dự án cho Claude Code: quy ước, agent, skill, hook, script truy vết và bộ xuất tài liệu Office, dùng cho cả vòng đời một dự án:

```
Yêu cầu → Thiết kế giao diện → Thiết kế kỹ thuật → Kế hoạch → Code từng task → Bàn giao
                                     ↑                                  ↓
                         Sửa lỗi và yêu cầu thay đổi quay lại bất kỳ lúc nào
```

Năm ý tưởng chính:

1. **Mọi thứ có mã.** Yêu cầu `REQ-NNN`, màn hình `SCR-NNN`, API `API-NNN`, quyết định `ADR-NNN`, lỗi `BUG-NNN`, task `TASK-NNN`…
   Mã đi xuyên suốt từ tài liệu tới test, commit và version.
2. **Mọi thứ nằm trong Git.** Tài liệu, thiết kế, quyết định và code ở cùng một repo, có lịch sử và tag.
   Lịch sử trò chuyện với Claude chỉ là nháp, không dùng để truy vết.
3. **Tài liệu gửi khách được sinh ra, không viết tay.** Word, PowerPoint, Excel được xuất từ file văn bản (Markdown, YAML, OpenAPI) trong Git.
   Sửa nguồn rồi xuất lại, nên tài liệu luôn khớp code, so được khác biệt giữa hai bản.
4. **Skill là quy trình, agent là người làm.** Mỗi pha có một skill. Skill gọi các agent; mỗi agent có đầu vào và báo cáo cố định.
5. **Luật được kiểm tự động.** Hook và CI chặn commit thiếu mã, yêu cầu chưa có test, tài liệu tham chiếu tới thứ không tồn tại; không phụ thuộc vào trí nhớ của Claude hay của người.

---

## Mục lục
1. [Bắt đầu nhanh](#1-bắt-đầu-nhanh)
2. [Quy trình làm việc](#2-quy-trình-làm-việc)
3. [Cấu trúc thư mục](#3-cấu-trúc-thư-mục)
4. [Mã định danh](#4-mã-định-danh)
5. [Bộ tài liệu Office](#5-bộ-tài-liệu-office)
6. [Skill](#6-skill)
7. [Agent](#7-agent)
8. [Version và tag](#8-version-và-tag)
9. [Git: branch và commit](#9-git-branch-và-commit)
10. [Chốt chặn tự động](#10-chốt-chặn-tự-động)
11. [Truy vết](#11-truy-vết)
12. [Tuỳ chỉnh khi dùng cho dự án thật](#12-tuỳ-chỉnh-khi-dùng-cho-dự-án-thật)
13. [Công cụ cần có](#13-công-cụ-cần-có)
14. [Câu hỏi thường gặp](#14-câu-hỏi-thường-gặp)

---

## 1. Bắt đầu nhanh

```bash
cp -r project-template ten-du-an
cd ten-du-an
rm -rf .git && git init -b main                              # lịch sử riêng cho dự án mới
git config core.hooksPath .githooks                          # bật kiểm tra mã REQ/BUG khi commit
python3 -m pip install --user -r scripts/office/requirements.txt   # thư viện xuất Excel, vẽ sơ đồ
python3 scripts/trace.py --check                             # thử: phải in "0 vấn đề"
python3 scripts/office/build_xlsx.py all                     # thử: xuất bộ Excel mẫu vào build/docs/
```

Sau đó:
1. Mở `CLAUDE.md`, điền các chỗ `<...>`: tên dự án, mục tiêu, công nghệ, lệnh build và test.
2. Mở `docs/specs/_meta.yml`, điền thông tin in trên trang bìa tài liệu (dự án, khách hàng, người lập, người duyệt).
3. Mở thư mục bằng Claude Code (desktop app hoặc `claude` trong terminal).
4. Bắt đầu bằng một câu, ví dụ:
   - *"Tôi muốn thiết kế website quản lý câu lạc bộ bóng đá…"* → skill `design-handoff`
   - *"Phân tích yêu cầu trong file email-khach-hang.txt"* → skill `requirement-intake`
   - *"Xuất bộ tài liệu thiết kế gửi khách"* → skill `office-docs`

> Lệnh `git config core.hooksPath .githooks` phải chạy lại mỗi lần clone repo, vì Git không lưu cấu hình này vào repo.

---

## 2. Quy trình làm việc

### 2.1 Toàn dự án

```mermaid
flowchart TD
    A[Yêu cầu thô] -->|requirement-intake| B[REQ-NNN approved]
    A -->|design-handoff| C[Thiết kế + màn hình<br/>Word, PPT, Excel thiết kế<br/>tag design-v1.0]
    C -->|requirement-analyst tách| B
    B -->|agent architect| D[ADR, API, CSDL,<br/>thiết kế chi tiết, cấu hình]
    D -->|task-breakdown| E[docs/plan.md<br/>TASK-NNN]
    E -->|implement-task<br/>lặp mỗi task| F[Code + test + PR<br/>nguồn tài liệu cập nhật theo]
    F -->|release-handover| G[Bàn giao + bộ tài liệu Office<br/>tag v1.0.0]
    H[Báo lỗi] -->|bug-fix| F
    I[Yêu cầu thay đổi] -->|requirement-intake<br/>+ design-update| B
```

| Pha | Bạn nói với Claude | Skill / agent | Đầu ra | Tag |
|---|---|---|---|---|
| 1. Yêu cầu | "Phân tích yêu cầu này: …" | `requirement-intake` → `requirement-analyst` | `docs/requirements/REQ-*.md` | |
| 2. Thiết kế giao diện | "Thiết kế website quản lý …" | `design-handoff` | Màn hình, `design/`, `data/`; Word yêu cầu tổng quan, PPT; Excel Thiết kế cơ bản, Sơ đồ màn hình, Message | `design-v1.0` |
| 3. Thiết kế kỹ thuật | "Thiết kế kỹ thuật cho REQ-001..005" | agent `architect` | ADR, `api/openapi.yml`, `docs/specs/db.yml`, `detail-design/`, `config.yml` | |
| 4. Kế hoạch | "Chia task cho REQ-001..005" | `task-breakdown` | `docs/plan.md` | |
| 5. Code | "Làm TASK-001" / "task tiếp theo" | `implement-task` | Branch, commit, PR; nguồn tài liệu (chi tiết, test case, API, cấu hình) cập nhật cùng code | |
| 6. Bàn giao | "Release 1.0.0" | `release-handover` → `doc-writer` | `docs/handover/`, `releases/v1.0.0/` (Word hướng dẫn build + 7 Excel) | `v1.0.0` |
| Sửa lỗi | "Khách báo lỗi: …" / dán log | `bug-fix` → `bug-fixer` | `docs/bugs/BUG-*.md`, test hồi quy, test case hồi quy | `v1.0.1` nếu hotfix |
| Thay đổi | "Khách muốn thêm …" | `requirement-intake` + `design-update` | REQ mới/sửa, màn hình mới, tài liệu thiết kế bản mới | `design-v1.1`, rồi `v1.1.0` |

Không cần nhớ tên skill: Claude tự chọn skill khi câu của bạn khớp với mô tả của skill. Muốn chắc chắn thì gọi đích danh, ví dụ *"dùng skill implement-task cho TASK-003"*.

### 2.2 Một task (skill `implement-task`)

```
Tạo branch feat/REQ-012-…
  → test-writer viết test từ AC, ghi test case UT-…       (test ĐỎ)
  → phiên chính code cho test xanh
  → cập nhật nguồn tài liệu nếu đổi: hàm (detail-design), bảng (db.yml),
    API (openapi.yml), message (messages.yml), biến môi trường (config.yml)
  → commit "feat(...): ... [REQ-012]"                      ← hook chặn nếu thiếu mã
  → reviewer kiểm tra, tối đa 3 vòng                       ← dừng nếu vẫn còn mục CHẶN
  → doc-writer ghi CHANGELOG
  → trace.py --check, build_xlsx.py all --check, cập nhật docs/plan.md
  → đề xuất mở PR                                          ← CI chạy lại hai lệnh kiểm tra
```

### 2.3 Một lỗi (skill `bug-fix`)

```
Báo lỗi → tạo BUG-NNN, xếp mức độ (critical → hotfix/ từ tag đang chạy)
  → bug-fixer viết test_BUGNNN_… (ĐỎ) + test case có bug: BUG-NNN
  → tìm nguyên nhân gốc → sửa tối thiểu (XANH)
  → reviewer → CHANGELOG "Fixed [BUG-NNN]" → PR
```

Nếu code làm đúng REQ nhưng REQ ghi sai ý khách hàng thì đó là **yêu cầu thay đổi**, không phải lỗi: đóng BUG với trạng thái `wontfix` và chuyển sang `requirement-intake`.

---

## 3. Cấu trúc thư mục

```
.
├── CLAUDE.md                  Luật Claude đọc đầu mỗi phiên
├── README.md                  File này
├── CHANGELOG.md               Lịch sử phần mềm (tag vX.Y.Z)
├── .env.example               Biến môi trường mẫu — sinh từ docs/specs/config.yml, không sửa tay
│
├── docs/
│   ├── conventions.md         Quy ước: mã ID, trạng thái, branch, commit, tag
│   ├── id-scheme.yml          Định dạng mọi loại mã — nguồn duy nhất cho hook, CI, script
│   ├── id-renames/            Bảng ánh xạ mã cũ → mã mới mỗi lần đổi (tạo khi cần)
│   ├── agents-io.md           Đầu vào / báo cáo của từng agent
│   ├── requirement.md         Yêu cầu tổng quan phần chung → Word (do design-handoff tạo)
│   ├── DESIGN-CHANGELOG.md    Lịch sử thiết kế, tag design-vX.Y (do design-handoff tạo)
│   ├── requirements/          REQ-NNN-*.md: mỗi yêu cầu một file, có tiêu chí chấp nhận
│   ├── adr/                   ADR-NNN-*.md: quyết định kỹ thuật và lý do
│   ├── bugs/                  BUG-NNN-*.md: lỗi, nguyên nhân gốc, test hồi quy
│   ├── plan.md                Bảng TASK-NNN
│   ├── traceability.md        Ma trận truy vết (tự tạo, không sửa tay)
│   ├── specs/                 Nguồn các file Excel (xem mục 5)
│   │   ├── _meta.yml          Thông tin trang bìa
│   │   ├── basic-design.yml   Màn hình, item, sự kiện, chuyển màn hình
│   │   ├── messages.yml       Message dùng chung
│   │   ├── db.yml             Bảng, cột, khoá ngoại (ERD)
│   │   ├── config.yml         Biến môi trường theo từng môi trường
│   │   ├── detail-design/     Mỗi module một file: hàm, xử lý, lỗi
│   │   └── unit-test/         Mỗi module một file: test case; results.example.yml
│   └── handover/              Tài liệu bàn giao: build-handbook.md (→ Word), cài đặt, vận hành, nghiệm thu…
│
├── design/
│   ├── pages/                 SCR-NNN-*: mã từng màn hình
│   ├── system/                Design System: token, thành phần
│   └── screenshots/           SCR-NNN-*.png: ảnh để so khi code, ảnh thu nhỏ trên Sơ đồ màn hình
├── data/                      Dữ liệu mẫu JSON tách từ màn hình
├── api/openapi.yml            Định nghĩa API (OpenAPI 3 + x-id, x-req, x-errors) → Excel Định nghĩa API
│
├── src/                       Mã nguồn
├── tests/                     Test, tên chứa mã REQ/BUG
├── build/                     File xuất thử (không vào Git): build/docs/*.xlsx, *.docx, *.png
├── releases/                  Bản chốt đã gửi đi, không sửa
│   ├── design-vX.Y_<ngày>/    bộ thiết kế: .md, .docx, .pptx, Excel thiết kế + ảnh
│   └── vX.Y.Z/                bộ phần mềm: Word hướng dẫn build + 7 Excel
│
├── scripts/trace.py           Tạo ma trận truy vết và kiểm tra
├── scripts/ids.py             Đọc docs/id-scheme.yml, kiểm commit message (dùng chung)
├── scripts/rename_ids.py      Đổi mã hàng loạt trên toàn repo (chạy thử / --write)
├── scripts/office/
│   ├── build_xlsx.py          Xuất 9 file Excel, kiểm tra tham chiếu (--check)
│   ├── draw_screenflow.py     Vẽ sơ đồ màn hình (PNG/SVG)
│   ├── requirements.txt       openpyxl, pyyaml, pillow
│   └── README.md              Bảng nguồn → lệnh xuất, cài công cụ
├── .githooks/commit-msg       Chặn commit thiếu mã (cho mọi người)
├── .github/
│   ├── workflows/trace.yml    CI: truy vết, nguồn tài liệu, commit message
│   └── pull_request_template.md
│
└── .claude/
    ├── settings.json          Quyền và hook của Claude
    ├── hooks/check-commit-msg.py
    ├── agents/                6 agent (mục 7)
    └── skills/                9 skill (mục 6); erd/scripts/draw_erd.py vẽ ERD
```

### Ai được ghi vào đâu

| Thư mục / file | Ai viết | Ai duyệt |
|---|---|---|
| `docs/requirements/` | `requirement-analyst` | Bạn (`draft` → `approved`) |
| `docs/requirement.md`, `design/`, `data/`, `docs/specs/basic-design.yml`, `messages.yml` (message màn hình) | `design-handoff`, `design-update` | Bạn ("oke tạm thời vậy", "chốt") |
| `docs/adr/`, `api/`, `docs/specs/db.yml`, `config.yml`, `detail-design/` | `architect` (rồi phiên chính cập nhật khi code) | Bạn (`proposed` → `accepted`) |
| `docs/plan.md` | `task-breakdown`, `implement-task` | Bạn |
| `src/` | Phiên chính, `bug-fixer` | `reviewer`, rồi bạn qua PR |
| `tests/`, `docs/specs/unit-test/` | `test-writer`, `bug-fixer` | `reviewer` |
| `docs/bugs/` | `bug-fix`, `bug-fixer` | `reviewer` |
| `CHANGELOG.md`, `docs/handover/` | `doc-writer` | Bạn khi release |
| `docs/traceability.md`, `.env.example` | Chỉ script (`trace.py`, `build_xlsx.py env-config --env-example`) | — |
| `releases/` | Script chốt version, `build_xlsx.py --outdir` | Không ai sửa sau khi tạo |

---

## 4. Mã định danh

| Mã | Là gì | Ở đâu | Trạng thái |
|---|---|---|---|
| `REQ-NNN` | Một yêu cầu kiểm thử được | `docs/requirements/REQ-NNN-slug.md` | `draft` → `approved` → `in-progress` → `done` / `deprecated` |
| `SCR-NNN` | Một màn hình | `design/pages/SCR-NNN-slug.*`, `basic-design.yml` | — |
| `API-NNN` | Một API | `x-id` trong `api/openapi.yml` | — |
| `ADR-NNN` | Một quyết định kỹ thuật | `docs/adr/ADR-NNN-slug.md` | `proposed` → `accepted` → `superseded` |
| `MOD-<TÊN>`, `FN-<TÊN>-NNN` | Module, hàm | `docs/specs/detail-design/<module>.yml` | — |
| `UT-<TÊN>-NNN` | Một unit test case | `docs/specs/unit-test/<module>.yml` | Kết quả: pass / fail / skip / not-run |
| `MSG-<E/W/I/C>NNN` | Một message (lỗi, cảnh báo, thông tin, xác nhận); 001–099 dùng chung, 101+ theo chức năng | `docs/specs/messages.yml` | `deprecated` khi bỏ |
| `CHỮ_HOA` | Một biến môi trường | `docs/specs/config.yml` | — |
| `BUG-NNN` | Một lỗi | `docs/bugs/BUG-NNN-slug.md` | `open` → `confirmed` → `fixing` → `fixed` / `wontfix` / `duplicate` |
| `TASK-NNN` | Một việc 0,5–2 ngày | dòng trong `docs/plan.md` | `todo` → `in-progress` → `done` |

Quy tắc:
- Mã **không bao giờ dùng lại**. Yêu cầu bị bỏ thì chuyển sang `deprecated`, không xoá file.
- REQ đã `approved` trở lên **phải có test**. BUG đã `fixed` **phải có test hồi quy**. CI sẽ kiểm tra.
- Tên test chứa mã để script nhận ra: `test_REQ012_AC2_...`, `test_BUG007_...`, hoặc `@Tag("REQ-012")`.
- Nội dung chỉ viết ở **một nơi**, chỗ khác ghi mã: màn hình và API ghi `MSG-…` chứ không chép câu thông báo; hàm ghi tên bảng chứ không chép định nghĩa cột.

### Đổi mã hoặc đổi quy ước mã

Định dạng của từng loại mã khai báo **một chỗ**: [`docs/id-scheme.yml`](docs/id-scheme.yml). Hook commit, CI, `trace.py`, `build_xlsx.py` cùng đọc file này, và báo mọi mã sai quy ước.

```bash
python3 scripts/ids.py show                                                    # xem quy ước đang dùng
python3 scripts/rename_ids.py apply --map MSG-E101=MSG-E201                    # đổi vài mã: chạy thử
python3 scripts/rename_ids.py apply --map MSG-E101=MSG-E201 --write            # rồi ghi
python3 scripts/rename_ids.py plan --kind REQ --to 'FR-{n:04d}' -o docs/id-renames/2026-12-13-req.yml   # đổi quy ước: lập bảng ánh xạ
```

- `rename_ids.py` đổi ở mọi nơi: nguồn tài liệu, API, code, test, tên file, cả dạng viết liền trong tên test (`test_REQ001_…`). Đổi chéo được, và dừng nếu mã mới trùng mã đã có.
- Không đụng `releases/`, ADR, CHANGELOG đã phát hành, lịch sử Git; mã cũ còn ở đó được liệt kê ra.
- Mã đã gửi khách thì không đổi: tạo mã mới, để mã cũ `deprecated`.
- Đổi quy ước cho cả dự án: viết ADR trước, lập bảng ánh xạ, sửa pattern, áp dụng, sửa ví dụ trong hướng dẫn. Từng bước: `docs/conventions.md`, mục "Đổi mã định danh".

Hoặc chỉ cần nói với Claude: *"đổi MSG-E101 thành MSG-E201"*, *"đổi mã yêu cầu sang dạng FR-0001"*.

Mẫu có sẵn: `docs/requirements/_TEMPLATE.md`, `docs/adr/_TEMPLATE.md`, `docs/bugs/_TEMPLATE.md`.
Ví dụ đã nối với nhau: `REQ-001` ↔ `SCR-001`, `SCR-002` ↔ `API-001`, `API-002` ↔ `FN-AUTH-001` ↔ bảng `users`, `login_histories` ↔ `MSG-E101`, `MSG-E102` ↔ `UT-AUTH-001..004` ↔ `BUG-001`.

---

## 5. Bộ tài liệu Office

### 5.1 Nguyên tắc

```mermaid
flowchart LR
    S[Nguồn trong Git<br/>Markdown · YAML · OpenAPI] -->|build_xlsx.py / md2docx.js / build_deck.js| O[File Office<br/>build/docs/ để xem thử]
    O -->|chốt version| R[releases/…<br/>gửi khách, không sửa]
    S -->|--check| K[Báo tham chiếu sai<br/>REQ, SCR, API, bảng, message, BUG…]
```

- **Không sửa file `.docx`, `.pptx`, `.xlsx`.** Sửa nguồn rồi xuất lại. Sửa tay trong Excel sẽ mất ở lần xuất sau.
- Mỗi lần chốt version xuất một bộ vào `releases/`. Bộ cũ giữ nguyên để đối chiếu.
- Mọi file Excel có trang bìa (lấy từ `_meta.yml`), lịch sử sửa đổi (lấy từ `history` trong nguồn), tên file có hậu tố version: `<MÃ DỰ ÁN>_<Tài liệu>_v<X.Y>.xlsx`.

### 5.2 Mười hai tài liệu

| # | Tài liệu | Dạng | Nguồn | Lệnh xuất | Đi theo |
|---|---|---|---|---|---|
| 1 | Yêu cầu tổng quan (phần chung: phạm vi, vai trò, quy định chung, phi chức năng, Design System) | Word | `docs/requirement.md` | `md2docx.js` | Thiết kế |
| 2 | Trình bày thiết kế | PPT | `docs/deck.json` + ảnh màn hình | `build_deck.js` | Thiết kế |
| 3 | Thiết kế cơ bản: chức năng, màn hình, item, xử lý sự kiện | Excel | `docs/specs/basic-design.yml` | `build_xlsx.py basic-design` | Thiết kế |
| 4 | Sơ đồ màn hình: sơ đồ chuyển màn hình có ảnh thu nhỏ, bảng chuyển | Excel + PNG/SVG | `basic-design.yml` (`transitions`) + `design/screenshots/` | `build_xlsx.py screen-flow` | Thiết kế |
| 5 | Danh sách message dùng chung (VI/EN, cách hiển thị, nơi dùng) | Excel | `docs/specs/messages.yml` | `build_xlsx.py common-message` | Thiết kế + phần mềm |
| 6 | Định nghĩa API: quy ước chung, mỗi API một sheet, schema | Excel | `api/openapi.yml` | `build_xlsx.py api` | Phần mềm |
| 7 | Thiết kế CSDL (ERD): sơ đồ, bảng, khoá ngoại, mỗi bảng một sheet | Excel + PNG/SVG | `docs/specs/db.yml` | `build_xlsx.py erd` | Phần mềm |
| 8 | Thiết kế chi tiết: module, hàm, xử lý từng bước, lỗi | Excel | `docs/specs/detail-design/*.yml` | `build_xlsx.py detail-design` | Phần mềm |
| 9 | Thông số cấu hình môi trường (env) theo local/dev/staging/production | Excel + `.env.example` | `docs/specs/config.yml` | `build_xlsx.py env-config [--env-example]` | Phần mềm |
| 10 | Unit test case | Excel | `docs/specs/unit-test/*.yml` | `build_xlsx.py unit-test-case` | Phần mềm |
| 11 | Báo cáo kết quả unit test (tỉ lệ đạt, kết luận, lỗi) | Excel | Test case + JUnit XML của lần chạy thật | `build_xlsx.py unit-test-report --junit …` | Phần mềm |
| 12 | Hướng dẫn build hệ thống | Word | `docs/handover/build-handbook.md` | `md2docx.js` | Phần mềm |

`build_xlsx.py` = `python3 scripts/office/build_xlsx.py`; `md2docx.js`, `build_deck.js` nằm ở `.claude/skills/design-update/scripts/`. Đầy đủ lệnh: `scripts/office/README.md` và skill `office-docs`.

### 5.3 Lệnh hay dùng

```bash
python3 scripts/office/build_xlsx.py all --check        # chỉ kiểm tra tham chiếu, không ghi file
python3 scripts/office/build_xlsx.py all                # xuất mọi Excel vào build/docs/ để xem thử
python3 scripts/office/build_xlsx.py unit-test-report --junit "target/surefire-reports/*.xml"
python3 scripts/office/build_xlsx.py env-config --env-example   # sinh lại .env.example
python3 .claude/skills/erd/scripts/draw_erd.py docs/specs/db.yml -o build/docs/erd.png   # chỉ vẽ ERD
python3 scripts/office/draw_screenflow.py -o build/docs/screenflow.png                   # chỉ vẽ sơ đồ màn hình
```

Thường bạn không gõ các lệnh này: nói với Claude *"xuất tài liệu thiết kế"*, *"xuất bộ tài liệu release 1.0.0"*, *"vẽ ERD"* là đủ. Skill sẽ xuất, render ra ảnh để tự kiểm tra từng trang, rồi gửi file cho bạn.

### 5.4 Hai sơ đồ vẽ tự động

ERD và Sơ đồ màn hình được vẽ bằng Python thuần + Pillow, **không cần Graphviz hay trình duyệt**, chạy được trên Linux, Windows, macOS. Font tiếng Việt tự tìm (DejaVu Sans, Arial, Segoe, Liberation, Noto); chỉ định riêng bằng biến `ERD_FONT`.

- **ERD:** bảng cha bên trái, bảng con bên phải theo khoá ngoại; gom bảng theo `group`; ký hiệu chân chim (`||` đúng một, `o|` không hoặc một, `o<` không hoặc nhiều).
- **Sơ đồ màn hình:** màn hình bắt đầu bên trái, đi theo luồng sang phải; mỗi khung có ảnh thu nhỏ; màu theo `group`; đường quay lại đi dưới đáy, không cắt qua khung; màn hình được nhắc tới nhưng chưa định nghĩa vẽ nét đứt.

CSDL hoặc luồng lớn (hơn ~15 bảng/màn hình một nhóm): vẽ từng nhóm bằng `--group`.

---

## 6. Skill

Skill là **quy trình của một pha**, nằm ở `.claude/skills/<tên>/SKILL.md`. Mỗi skill có: đầu vào, các bước, agent được gọi, điều kiện dừng, checklist kết thúc.

| Skill | Dùng khi | Gọi agent | Kết quả |
|---|---|---|---|
| `requirement-intake` | Có yêu cầu mới hoặc yêu cầu thay đổi | `requirement-analyst` | REQ có AC, câu hỏi mở được gom lại hỏi một lần |
| `design-handoff` | Thiết kế website/app mới | `requirement-analyst` (tách REQ) | Design System, màn hình, dữ liệu mẫu; Word, PPT, Excel Thiết kế cơ bản, Sơ đồ màn hình, Message; tag `design-v1.0` |
| `design-update` | Thiết kế hoặc yêu cầu thay đổi sau v1.0 | `requirement-analyst`, đề xuất `architect` | Nguồn và tài liệu đồng bộ, `DESIGN-CHANGELOG`, tag `design-vX.Y` |
| `task-breakdown` | Lập kế hoạch cho các REQ đã duyệt | `architect` nếu thiếu thiết kế | `docs/plan.md` |
| `implement-task` | Làm một task | `test-writer` → `reviewer` → `doc-writer` | Branch, commit, test xanh, nguồn tài liệu khớp code, đề xuất PR |
| `bug-fix` | Có báo lỗi, log hoặc test đỏ | `bug-fixer` → `reviewer` | BUG đã sửa, có test hồi quy |
| `release-handover` | Ra bản phần mềm | `doc-writer` | CHANGELOG, `docs/handover/`, biên bản nghiệm thu, Word hướng dẫn build + 7 Excel trong `releases/vX.Y.Z/`, tag `vX.Y.Z` |
| `office-docs` | Xuất tài liệu Office, hoặc khi skill khác cần | — | 12 tài liệu ở mục 5, đã render kiểm tra |
| `erd` | Vẽ sơ đồ CSDL, thêm/đổi bảng, dựng `db.yml` từ SQL/entity có sẵn | — | Ảnh ERD PNG/SVG từ `docs/specs/db.yml` |

> `design-handoff` và `design-update` là **bản của dự án**, được chỉnh từ hai skill cá nhân `design-to-handoff` và `design-doc-update` cho khớp quy ước này (mã SCR/REQ, tag `design-vX.Y`, nguồn Excel, commit qua được hook).
> Trong repo này luôn dùng bản của dự án. Bản cá nhân không biết về tag, CHANGELOG, nguồn Excel và hook của repo.

---

## 7. Agent

Agent là **người làm một việc cụ thể**, chạy trong ngữ cảnh riêng, nằm ở `.claude/agents/<tên>.md`.
Mỗi agent có **đầu vào bắt buộc**, **phạm vi được ghi** và **khuôn báo cáo cố định**. Chi tiết xem `docs/agents-io.md`.

| Agent | Việc | Đầu vào bắt buộc | Được ghi vào | Dừng khi |
|---|---|---|---|---|
| `requirement-analyst` | Viết REQ và AC từ yêu cầu thô | `nguon`, `loai` | `docs/requirements/` | Yêu cầu quá mơ hồ, hoặc mâu thuẫn với REQ đã duyệt |
| `architect` | So sánh phương án, viết ADR, API, CSDL, thiết kế chi tiết, cấu hình | `req` (đã approved) | `docs/adr/`, `api/`, `docs/specs/db.yml`, `detail-design/`, `messages.yml` (lỗi API), `config.yml` | REQ chưa duyệt |
| `test-writer` | Viết test từ AC, không dựa vào code; ghi test case | `req` | `tests/`, `docs/specs/unit-test/` | AC mơ hồ |
| `bug-fixer` | Tái hiện → tìm nguyên nhân → sửa | `bug` | `src/`, `tests/`, `docs/specs/unit-test/`, file BUG | Không tái hiện được |
| `reviewer` | Review theo checklist | `pham_vi`, `ma` | **không ghi gì** | — |
| `doc-writer` | CHANGELOG, tài liệu bàn giao, xuất tài liệu Office khi release | `muc_dich` | `CHANGELOG.md`, `docs/handover/`, `releases/vX.Y.Z/` | — |

Mọi báo cáo mở đầu bằng 5 dòng giống nhau:

```markdown
## Báo cáo <agent>
- **Mã xử lý:** REQ-012
- **Kết quả:** XONG | CẦN NGƯỜI DÙNG | DỪNG
- **File đã tạo/sửa:** …
- **Cần người dùng quyết định:** …
- **Bước tiếp theo đề xuất:** …
```

Phiên chính xử lý theo dòng **Kết quả**:
- `XONG`: đi tiếp sang bước được đề xuất.
- `CẦN NGƯỜI DÙNG`: hỏi bạn, rồi gọi lại agent.
- `DỪNG`: báo lý do và không tự làm thay agent.

---

## 8. Version và tag

Dự án có **hai dòng version độc lập**:

| | Thiết kế | Phần mềm |
|---|---|---|
| Gồm | `requirement.md`, `design/`, `data/`; Word yêu cầu tổng quan, PPT, Excel Thiết kế cơ bản, Sơ đồ màn hình, Message | Code, test, tài liệu bàn giao; Word hướng dẫn build, Excel Định nghĩa API, ERD, Thiết kế chi tiết, Cấu hình env, Message, Unit test case, Báo cáo unit test |
| Lịch sử | `docs/DESIGN-CHANGELOG.md` (Thêm / Sửa / Bỏ) | `CHANGELOG.md` (Added / Changed / Fixed) |
| Tag | `design-v1.0`, `design-v1.1` | `v1.0.0`, `v1.0.1` |
| Bản chốt | `releases/design-v1.1_2026-12-20/` | `releases/v1.0.0/` |
| Skill | `design-handoff`, `design-update` | `release-handover` |

Cách đánh số:
- **Thiết kế:** X.0 khi đổi phạm vi lớn; X.Y khi thêm hoặc sửa yêu cầu, màn hình; X.Y.Z khi chỉ sửa câu chữ hoặc số liệu mẫu.
- **Phần mềm:** SemVer. MAJOR khi phá tương thích, MINOR khi thêm tính năng, PATCH khi sửa lỗi.

Thường thì `design-v1.1` được chốt trước, rồi code xong mới ra `v1.1.0`.
Mỗi file nguồn của tài liệu có `history` riêng (version, ngày, người sửa, nội dung), in ra sheet "Lịch sử sửa đổi".
Claude không tự tạo tag hay push. Bạn phải nói "chốt" hoặc "release" thì mới có tag.

---

## 9. Git: branch và commit

| Việc | Branch | Commit |
|---|---|---|
| Tính năng | `feat/REQ-012-dang-nhap-otp` | `feat(auth): đăng nhập bằng OTP [REQ-012]` |
| Sửa lỗi | `fix/BUG-007-otp-het-han` | `fix(auth): OTP hết hạn sớm [BUG-007] [REQ-012]` |
| Lỗi gấp trên production | `hotfix/BUG-009-…` (tách từ tag đang chạy) | `fix(...): … [BUG-009]` |
| Thiết kế | (tuỳ) | `docs(design): lọc theo sân [REQ-014]` · `docs(design): chốt design-v1.1 — …` |
| Nguồn tài liệu | (cùng branch với code) | `docs(specs): thêm FN-AUTH-002 [REQ-012]` |
| Việc chung | | `chore: …`, `docs: …`, `ci: …`, `build: …`, `style: …`, `test: …` (không cần mã) |

- Không commit thẳng vào `main`. Mọi thay đổi vào `main` đều đi qua PR dùng mẫu `.github/pull_request_template.md`.
- Commit do Claude tạo có dòng `Co-Authored-By: Claude`, nên biết được commit nào do AI làm.
- Đổi API, bảng, biến môi trường thì sửa nguồn tài liệu **trong cùng commit** với code, để mỗi commit đều có tài liệu khớp.

---

## 10. Chốt chặn tự động

| Chốt | Chạy khi | Chặn gì |
|---|---|---|
| `.claude/hooks/check-commit-msg.py` | Claude chạy `git commit` | Message thiếu mã REQ/BUG theo `docs/id-scheme.yml` (trừ các kiểu chore/docs/ci/build/style/test) |
| `.githooks/commit-msg` | Bất kỳ ai commit (cần `core.hooksPath`) | Như trên |
| `.claude/settings.json` | Claude chạy `git push`, `git tag`, `git merge` | Luôn phải hỏi bạn trước |
| `scripts/trace.py --check` | Cuối mỗi task, mỗi lần sửa lỗi, khi release | REQ đã duyệt chưa có test, BUG đã sửa chưa có test hồi quy, tham chiếu SCR/ADR/REQ không tồn tại |
| `scripts/office/build_xlsx.py all --check` | Cuối mỗi task, khi chốt version | Mã sai quy ước `id-scheme.yml`; tham chiếu tới REQ, SCR, API, bảng, cột, message, BUG không tồn tại; test case trỏ tới hàm test chưa có; REQ đã duyệt chưa có test case; khoá ngoại sai; bí mật ghi giá trị thật trong `config.yml`; `.env.example` lệch nguồn |
| `.github/workflows/trace.yml` | Mỗi PR và mỗi lần push vào `main` | Hai lệnh kiểm tra trên, và message của mọi commit trong PR |
| Skill `implement-task` | Mỗi task | Review còn mục CHẶN sau 3 vòng → dừng và hỏi bạn |

---

## 11. Truy vết

Bắt đầu từ một mã là tìm ra mọi thứ liên quan:

```bash
python3 scripts/trace.py --req REQ-001     # REQ → màn hình, API, ADR, bug, test, commit
python3 scripts/trace.py --req BUG-001     # BUG → REQ, version lỗi/sửa, test hồi quy, commit
python3 scripts/trace.py                   # làm mới docs/traceability.md
python3 scripts/trace.py --check           # làm mới + kiểm tra (exit 1 nếu có vấn đề)
```

```bash
git log --grep="REQ-012" --oneline                      # commit của một yêu cầu
git blame src/auth/OtpService.java                      # dòng code này từ commit nào
git bisect start <bản-lỗi> <bản-tốt>                    # tìm commit gây lỗi
git tag -n -l 'design-v*'                               # các version thiết kế
git diff design-v1.0 design-v1.1 -- docs/ design/       # thiết kế đổi gì
git diff v1.0.0 v1.1.0 -- docs/specs/ api/              # tài liệu kỹ thuật đổi gì giữa hai bản
git show design-v1.0:docs/requirement.md                # xem tài liệu bản cũ
```

Các file Excel cũng tự nối mã với nhau: Định nghĩa API có cột "Màn hình gọi", ERD có cột "Dùng bởi hàm", Message có cột "Dùng ở", Sơ đồ màn hình có "Đến từ / Đi tới / API gọi", Báo cáo unit test nối case với BUG.

Muốn biết **vì sao** một việc được làm như vậy:

| Câu hỏi | Xem ở đâu |
|---|---|
| Khách hàng yêu cầu gì, khi nào, ai yêu cầu | File REQ: trường `source` và bảng "Lịch sử" |
| Vì sao chọn công nghệ hoặc cách làm này | ADR (`adrs:` trong REQ) |
| Lỗi do đâu, sửa thế nào | File BUG: mục "Nguyên nhân gốc" và "Cách sửa" |
| Bản gửi khách ngày đó trông thế nào | `releases/design-vX.Y_<ngày>/`, `releases/vX.Y.Z/` |
| Agent đã kết luận gì khi review | Mô tả PR (dán 5 dòng đầu báo cáo) |

---

## 12. Tuỳ chỉnh khi dùng cho dự án thật

**Bắt buộc:**
- [ ] `CLAUDE.md`: điền tên dự án, mục tiêu, công nghệ, lệnh build và test.
- [ ] `docs/specs/_meta.yml`: thông tin trang bìa tài liệu.
- [ ] Xoá hoặc thay các file ví dụ (màn hình đăng nhập):
  - `docs/requirements/REQ-001-dang-nhap.md`, `design/pages/SCR-001-dang-nhap.md`
  - `docs/adr/ADR-001-ghi-lai-quyet-dinh-bang-adr.md` (hoặc giữ lại, vì đây là quyết định thật cho dự án)
  - `docs/bugs/BUG-001-*.md`, `tests/REQ-001.example.test.md`, dòng TASK-001 trong `docs/plan.md`
  - Nội dung mẫu trong `docs/specs/` (`basic-design.yml`, `db.yml`, `detail-design/auth.yml`, `unit-test/auth.yml`) và `api/openapi.yml`: giữ khung và chú thích đầu file, thay phần dữ liệu
  - `docs/specs/messages.yml`: giữ message dùng chung (0xx) nếu hợp, bỏ message đăng nhập (1xx)
  - `docs/specs/config.yml`: sửa môi trường và biến theo hạ tầng thật, rồi `build_xlsx.py env-config --env-example`
  - `docs/handover/build-handbook.md`: điền các chỗ `<...>` theo công nghệ thật
- [ ] Chạy `python3 scripts/trace.py` và `python3 scripts/office/build_xlsx.py all --check`.
- [ ] `.github/workflows/trace.yml`: bỏ comment bước "Test" và điền lệnh test.

**Tuỳ chọn:**
- `scripts/trace.py`: thêm thư mục test vào `TEST_DIRS` hoặc đuôi file vào `CODE_EXT` nếu ngôn ngữ của bạn chưa có.
- `.claude/settings.json`: thêm lệnh build và test vào `allow` để Claude không phải hỏi mỗi lần.
- Có mẫu tài liệu riêng của công ty: sửa phần định dạng trong `scripts/office/build_xlsx.py` (màu, font, trang bìa) hoặc màu nhấn Word bằng `--accent`.
- Thêm agent mới: tạo `.claude/agents/<tên>.md` theo khuôn của `docs/agents-io.md`, rồi thêm một dòng vào bảng ở mục 7.
- Thêm skill mới: tạo `.claude/skills/<tên>/SKILL.md`. Trường `description` phải chứa những câu người dùng hay nói thì Claude mới tự gọi đúng lúc.

---

## 13. Công cụ cần có

| Công cụ | Dùng cho | Bắt buộc? |
|---|---|---|
| Git, Python 3.8+ | Hook, `trace.py`, script version thiết kế | Có |
| Claude Code (desktop app hoặc CLI) | Chạy skill và agent | Có |
| Python `openpyxl`, `pyyaml`, `pillow` | Xuất 9 file Excel, vẽ ERD và Sơ đồ màn hình, tạo nền slide | Khi xuất tài liệu; CI tự cài |
| Node.js + `docx`, `pptxgenjs` | Xuất Word (yêu cầu tổng quan, hướng dẫn build) và PPT | Khi xuất Word/PPT |
| Chrome hoặc Chromium | Chụp màn hình thiết kế (`capture.sh`) | Khi làm tài liệu thiết kế |
| LibreOffice, `pdftoppm` | Render `.docx`/`.pptx`/`.xlsx` ra ảnh để kiểm tra | Khi xuất tài liệu Office |
| GitHub (Actions) | Chạy CI | Không, mọi thứ chạy được ở máy |

Không cần Graphviz: hai sơ đồ đều vẽ bằng Python.

Cài một lần (chi tiết: `scripts/office/README.md`):

```bash
python3 -m pip install --user -r scripts/office/requirements.txt
```

```bash
npm install --prefix scripts/office docx pptxgenjs
```

Rồi chạy script Node với `NODE_PATH=scripts/office/node_modules`.

---

## 14. Câu hỏi thường gặp

**Có bắt buộc dùng GitHub không?**
Không. Git cục bộ đủ để có lịch sử, tag và truy vết. GitHub chỉ thêm CI và PR. Nếu không push lên đâu, hãy nhớ sao lưu cả thư mục, kể cả `.git`.

**`docs/requirement.md`, `basic-design.yml` và `docs/requirements/REQ-*.md` khác nhau thế nào?**
`requirement.md` là phần **chung** của hệ thống (phạm vi, vai trò, quy định chung, phi chức năng, Design System), xuất ra Word.
`basic-design.yml` là chi tiết **từng màn hình** (item, sự kiện, chuyển màn hình), xuất ra Excel Thiết kế cơ bản và Sơ đồ màn hình.
`REQ-*.md` là từng yêu cầu tách lẻ có tiêu chí chấp nhận, dùng làm đầu vào cho test, task và truy vết. Hai file trên ghi mã `REQ-NNN` để trỏ tới.

**Khách hàng sửa trực tiếp vào file Excel gửi về thì sao?**
Coi đó là góp ý: Claude đọc file, so với nguồn, chép thay đổi vào YAML/Markdown (hỏi bạn những chỗ không rõ), rồi xuất lại. Không dùng file khách sửa làm bản gốc.

**Máy không có LibreOffice hoặc Node.js thì có xuất được không?**
Excel, ERD và Sơ đồ màn hình chỉ cần Python. Word/PPT cần Node.js. LibreOffice chỉ dùng để render ảnh kiểm tra; thiếu thì vẫn xuất được, nhưng Claude sẽ báo là chưa kiểm tra bằng mắt.

**Claude quên quy tắc thì sao?**
Những quy tắc quan trọng không dựa vào trí nhớ: hook chặn commit sai, CI chặn PR thiếu test hoặc tài liệu tham chiếu sai, `settings.json` bắt hỏi trước khi push, tag hay merge.
`CLAUDE.md` được đọc lại ở đầu mỗi phiên.

**Muốn làm nhanh, bỏ bớt bước được không?**
Được. Các skill là quy trình mặc định, không phải bắt buộc. Bạn có thể nói *"sửa nhanh chỗ này, không cần review"*.
Dù vậy, hook và CI vẫn chạy: commit vẫn cần mã, REQ đã duyệt vẫn cần test.

**Vì sao skill thiết kế trong repo khác tên với skill cá nhân?**
Khi trùng tên, Claude Code ưu tiên skill cá nhân (`~/.claude/skills`) hơn skill của dự án. Đặt tên khác thì bản đã chỉnh cho dự án mới thực sự được dùng.
Bản cá nhân vẫn còn để dùng cho các dự án khác.

**Lịch sử trò chuyện với Claude có cần lưu không?**
Không. Những gì cần giữ đã nằm trong file: câu hỏi và câu trả lời ở bảng "Lịch sử" của REQ, quyết định ở ADR, nguyên nhân lỗi ở BUG, kết luận review ở PR, thay đổi tài liệu ở `history` của từng nguồn.
