# Project template — làm dự án phần mềm cùng Claude, từ thiết kế đến bàn giao

Khung dự án cho Claude Code: quy ước, agent, skill, hook và script truy vết, dùng cho cả vòng đời một dự án:

```
Yêu cầu → Thiết kế giao diện → Thiết kế kỹ thuật → Kế hoạch → Code từng task → Bàn giao
                                     ↑                                  ↓
                         Sửa lỗi và yêu cầu thay đổi quay lại bất kỳ lúc nào
```

Bốn ý tưởng chính:

1. **Mọi thứ có mã.** Yêu cầu `REQ-NNN`, màn hình `SCR-NNN`, quyết định `ADR-NNN`, lỗi `BUG-NNN`, task `TASK-NNN`.
   Mã đi xuyên suốt từ tài liệu tới test, commit và version.
2. **Mọi thứ nằm trong Git.** Tài liệu, thiết kế, quyết định và code ở cùng một repo, có lịch sử và tag.
   Lịch sử trò chuyện với Claude chỉ là nháp, không dùng để truy vết.
3. **Skill là quy trình, agent là người làm.** Mỗi pha có một skill. Skill gọi các agent; mỗi agent có đầu vào và báo cáo cố định.
4. **Luật được kiểm tự động.** Hook và CI chặn commit thiếu mã và yêu cầu chưa có test, nên không phụ thuộc vào trí nhớ của Claude hay của người.

---

## Mục lục
1. [Bắt đầu nhanh](#1-bắt-đầu-nhanh)
2. [Quy trình làm việc](#2-quy-trình-làm-việc)
3. [Cấu trúc thư mục](#3-cấu-trúc-thư-mục)
4. [Mã định danh](#4-mã-định-danh)
5. [Skill](#5-skill)
6. [Agent](#6-agent)
7. [Version và tag](#7-version-và-tag)
8. [Git: branch và commit](#8-git-branch-và-commit)
9. [Chốt chặn tự động](#9-chốt-chặn-tự-động)
10. [Truy vết](#10-truy-vết)
11. [Tuỳ chỉnh khi dùng cho dự án thật](#11-tuỳ-chỉnh-khi-dùng-cho-dự-án-thật)
12. [Công cụ cần có](#12-công-cụ-cần-có)
13. [Câu hỏi thường gặp](#13-câu-hỏi-thường-gặp)

---

## 1. Bắt đầu nhanh

```bash
cp -r project-template ten-du-an
cd ten-du-an
rm -rf .git && git init -b main          # lịch sử riêng cho dự án mới
git config core.hooksPath .githooks      # bật kiểm tra mã REQ/BUG khi commit
python3 scripts/trace.py --check         # thử: phải in "0 vấn đề"
```

Sau đó:
1. Mở `CLAUDE.md`, điền các chỗ `<...>`: tên dự án, mục tiêu, công nghệ, lệnh build và test.
2. Mở thư mục bằng Claude Code (desktop app hoặc `claude` trong terminal).
3. Bắt đầu bằng một câu, ví dụ:
   - *"Tôi muốn thiết kế website quản lý câu lạc bộ bóng đá…"* → skill `design-handoff`
   - *"Phân tích yêu cầu trong file email-khach-hang.txt"* → skill `requirement-intake`

> Lệnh `git config core.hooksPath .githooks` phải chạy lại mỗi lần clone repo, vì Git không lưu cấu hình này vào repo.

---

## 2. Quy trình làm việc

### 2.1 Toàn dự án

```mermaid
flowchart TD
    A[Yêu cầu thô] -->|requirement-intake| B[REQ-NNN approved]
    A -->|design-handoff| C[Thiết kế + requirement.md<br/>tag design-v1.0]
    C -->|requirement-analyst tách| B
    B -->|agent architect| D[ADR + openapi.yml]
    D -->|task-breakdown| E[docs/plan.md<br/>TASK-NNN]
    E -->|implement-task<br/>lặp mỗi task| F[Code + test + PR]
    F -->|release-handover| G[Bàn giao<br/>tag v1.0.0]
    H[Báo lỗi] -->|bug-fix| F
    I[Yêu cầu thay đổi] -->|requirement-intake<br/>+ design-update| B
```

| Pha | Bạn nói với Claude | Skill / agent | Đầu ra | Tag |
|---|---|---|---|---|
| 1. Yêu cầu | "Phân tích yêu cầu này: …" | `requirement-intake` → `requirement-analyst` | `docs/requirements/REQ-*.md` | |
| 2. Thiết kế giao diện | "Thiết kế website quản lý …" | `design-handoff` | `docs/requirement.md`, `design/`, `data/`, `.docx`, `.pptx` | `design-v1.0` |
| 3. Thiết kế kỹ thuật | "Thiết kế kỹ thuật cho REQ-001..005" | agent `architect` | `docs/adr/`, `api/openapi.yml` | |
| 4. Kế hoạch | "Chia task cho REQ-001..005" | `task-breakdown` | `docs/plan.md` | |
| 5. Code | "Làm TASK-001" / "task tiếp theo" | `implement-task` | branch, commit, PR | |
| 6. Bàn giao | "Release 1.0.0" | `release-handover` → `doc-writer` | `docs/handover/`, `releases/v1.0.0/` | `v1.0.0` |
| Sửa lỗi | "Khách báo lỗi: …" / dán log | `bug-fix` → `bug-fixer` | `docs/bugs/BUG-*.md`, test hồi quy | `v1.0.1` nếu hotfix |
| Thay đổi | "Khách muốn thêm …" | `requirement-intake` + `design-update` | REQ mới/sửa, màn hình mới | `design-v1.1`, rồi `v1.1.0` |

Không cần nhớ tên skill: Claude tự chọn skill khi câu của bạn khớp với mô tả của skill. Muốn chắc chắn thì gọi đích danh, ví dụ *"dùng skill implement-task cho TASK-003"*.

### 2.2 Một task (skill `implement-task`)

```
Tạo branch feat/REQ-012-…
  → test-writer viết test từ AC                (test ĐỎ)
  → phiên chính code cho test xanh
  → commit "feat(...): ... [REQ-012]"          ← hook chặn nếu thiếu mã
  → reviewer kiểm tra, tối đa 3 vòng           ← dừng nếu vẫn còn mục CHẶN
  → doc-writer ghi CHANGELOG
  → trace.py --check, cập nhật docs/plan.md
  → đề xuất mở PR                              ← CI chạy trace.py --check
```

### 2.3 Một lỗi (skill `bug-fix`)

```
Báo lỗi → tạo BUG-NNN, xếp mức độ (critical → hotfix/ từ tag đang chạy)
  → bug-fixer viết test_BUGNNN_… (ĐỎ) → tìm nguyên nhân gốc → sửa tối thiểu (XANH)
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
│
├── docs/
│   ├── conventions.md         Quy ước: mã ID, trạng thái, branch, commit, tag
│   ├── agents-io.md           Đầu vào / báo cáo của từng agent
│   ├── requirement.md         Yêu cầu tổng quan phần chung → Word (do design-handoff tạo)
│   ├── DESIGN-CHANGELOG.md    Lịch sử thiết kế, tag design-vX.Y (do design-handoff tạo)
│   ├── requirements/          REQ-NNN-*.md: mỗi yêu cầu một file, có tiêu chí chấp nhận
│   ├── adr/                   ADR-NNN-*.md: quyết định kỹ thuật và lý do
│   ├── bugs/                  BUG-NNN-*.md: lỗi, nguyên nhân gốc, test hồi quy
│   ├── plan.md                Bảng TASK-NNN
│   ├── traceability.md        Ma trận truy vết (tự tạo, không sửa tay)
│   ├── specs/                 Nguồn 7 file Excel: basic-design, db (ERD), messages, config, detail-design/, unit-test/
│   └── handover/              Tài liệu bàn giao: build-handbook.md (→ Word), cài đặt, vận hành, nghiệm thu…
│
├── design/
│   ├── pages/                 SCR-NNN-*: mã từng màn hình
│   ├── system/                Design System: token, thành phần
│   └── screenshots/           SCR-NNN-*.png: ảnh để so khi code
├── data/                      Dữ liệu mẫu JSON tách từ màn hình
├── api/openapi.yml            Hợp đồng API, trường x-req gắn với REQ
│
├── src/                       Mã nguồn
├── tests/                     Test, tên chứa mã REQ/BUG
├── releases/                  Bản chốt đã gửi đi, không sửa
│   ├── design-vX.Y_<ngày>/    bản chốt thiết kế (.md .docx .pptx + ảnh)
│   └── vX.Y.Z/                bản phát hành phần mềm
│
├── scripts/trace.py           Tạo ma trận truy vết và kiểm tra
├── scripts/office/            Xuất Excel (build_xlsx.py), vẽ sơ đồ màn hình (draw_screenflow.py), hướng dẫn cài
├── .githooks/commit-msg       Chặn commit thiếu mã (cho mọi người)
├── .github/
│   ├── workflows/trace.yml    CI: kiểm tra truy vết và commit message
│   └── pull_request_template.md
│
└── .claude/
    ├── settings.json          Quyền và hook của Claude
    ├── hooks/check-commit-msg.py
    ├── agents/                6 agent
    └── skills/                9 skill
```

### Ai được ghi vào đâu

| Thư mục | Ai viết | Ai duyệt |
|---|---|---|
| `docs/requirements/` | `requirement-analyst` | Bạn (`draft` → `approved`) |
| `docs/requirement.md`, `design/`, `data/` | `design-handoff`, `design-update` | Bạn ("oke tạm thời vậy", "chốt") |
| `docs/adr/`, `api/` | `architect` | Bạn (`proposed` → `accepted`) |
| `docs/plan.md` | `task-breakdown`, `implement-task` | Bạn |
| `src/` | Phiên chính, `bug-fixer` | `reviewer`, rồi bạn qua PR |
| `tests/` | `test-writer`, `bug-fixer` | `reviewer` |
| `docs/bugs/` | `bug-fix`, `bug-fixer` | `reviewer` |
| `CHANGELOG.md`, `docs/handover/` | `doc-writer` | Bạn khi release |
| `docs/traceability.md` | Chỉ `scripts/trace.py` | — |
| `releases/` | Script chốt version | Không ai sửa sau khi tạo |

---

## 4. Mã định danh

| Mã | Là gì | File | Trạng thái |
|---|---|---|---|
| `REQ-NNN` | Một yêu cầu kiểm thử được | `docs/requirements/REQ-NNN-slug.md` | `draft` → `approved` → `in-progress` → `done` / `deprecated` |
| `SCR-NNN` | Một màn hình | `design/pages/SCR-NNN-slug.*` | — |
| `ADR-NNN` | Một quyết định kỹ thuật | `docs/adr/ADR-NNN-slug.md` | `proposed` → `accepted` → `superseded` |
| `BUG-NNN` | Một lỗi | `docs/bugs/BUG-NNN-slug.md` | `open` → `confirmed` → `fixing` → `fixed` / `wontfix` / `duplicate` |
| `TASK-NNN` | Một việc 0,5–2 ngày | dòng trong `docs/plan.md` | `todo` → `in-progress` → `done` |

Quy tắc:
- Mã **không bao giờ dùng lại**. Yêu cầu bị bỏ thì chuyển sang `deprecated`, không xoá file.
- REQ đã `approved` trở lên **phải có test**. BUG đã `fixed` **phải có test hồi quy**. CI sẽ kiểm tra.
- Tên test chứa mã để script nhận ra: `test_REQ012_AC2_...`, `test_BUG007_...`, hoặc `@Tag("REQ-012")`.

Mẫu có sẵn: `docs/requirements/_TEMPLATE.md`, `docs/adr/_TEMPLATE.md`, `docs/bugs/_TEMPLATE.md`.
Ví dụ đã nối với nhau: `REQ-001` ↔ `SCR-001` ↔ `ADR-001` ↔ `BUG-001` ↔ test.

---

## 5. Skill

Skill là **quy trình của một pha**, nằm ở `.claude/skills/<tên>/SKILL.md`. Mỗi skill có: đầu vào, các bước, agent được gọi, điều kiện dừng, checklist kết thúc.

| Skill | Dùng khi | Gọi agent | Kết quả |
|---|---|---|---|
| `requirement-intake` | Có yêu cầu mới hoặc yêu cầu thay đổi | `requirement-analyst` | REQ có AC, câu hỏi mở được gom lại hỏi một lần |
| `design-handoff` | Thiết kế website/app mới | `requirement-analyst` (tách REQ) | Design System, màn hình, `requirement.md`, `.docx`, `.pptx`, dữ liệu mẫu, tag `design-v1.0` |
| `design-update` | Thiết kế hoặc yêu cầu thay đổi sau v1.0 | `requirement-analyst`, đề xuất `architect` | Tài liệu đồng bộ, `DESIGN-CHANGELOG`, tag `design-vX.Y` |
| `task-breakdown` | Lập kế hoạch cho các REQ đã duyệt | `architect` nếu thiếu thiết kế | `docs/plan.md` |
| `implement-task` | Làm một task | `test-writer` → `reviewer` → `doc-writer` | Branch, commit, test xanh, đề xuất PR |
| `bug-fix` | Có báo lỗi, log hoặc test đỏ | `bug-fixer` → `reviewer` | BUG đã sửa, có test hồi quy |
| `release-handover` | Ra bản phần mềm | `doc-writer` | CHANGELOG, `docs/handover/`, biên bản nghiệm thu, 3 Excel (thiết kế chi tiết, UT case, UT report), tag `vX.Y.Z` |
| `office-docs` | Xuất tài liệu Office, hoặc khi skill khác cần | — | 2 Word (yêu cầu tổng quan, hướng dẫn build), PPT, 9 Excel (thiết kế cơ bản, sơ đồ màn hình, định nghĩa API, chi tiết, CSDL/ERD, UT case, UT report, message, cấu hình env) |
| `erd` | Vẽ sơ đồ CSDL, thêm/đổi bảng, cần ảnh ERD | — | Ảnh PNG/SVG từ `docs/specs/db.yml` (Python thuần, không cần Graphviz) |

> `design-handoff` và `design-update` là **bản của dự án**, được chỉnh từ hai skill cá nhân `design-to-handoff` và `design-doc-update` cho khớp quy ước này (mã SCR/REQ, tag `design-vX.Y`, commit qua được hook).
> Trong repo này luôn dùng bản của dự án. Bản cá nhân không biết về tag, CHANGELOG và hook của repo.

---

## 6. Agent

Agent là **người làm một việc cụ thể**, chạy trong ngữ cảnh riêng, nằm ở `.claude/agents/<tên>.md`.
Mỗi agent có **đầu vào bắt buộc**, **phạm vi được ghi** và **khuôn báo cáo cố định**. Chi tiết xem `docs/agents-io.md`.

| Agent | Việc | Đầu vào bắt buộc | Được ghi vào | Dừng khi |
|---|---|---|---|---|
| `requirement-analyst` | Viết REQ và AC từ yêu cầu thô | `nguon`, `loai` | `docs/requirements/` | Yêu cầu quá mơ hồ, hoặc mâu thuẫn với REQ đã duyệt |
| `architect` | So sánh phương án, viết ADR, API, CSDL, thiết kế chi tiết | `req` (đã approved) | `docs/adr/`, `api/`, `docs/specs/db.yml`, `docs/specs/detail-design/` | REQ chưa duyệt |
| `test-writer` | Viết test từ AC, không dựa vào code; ghi test case | `req` | `tests/`, `docs/specs/unit-test/` | AC mơ hồ |
| `bug-fixer` | Tái hiện → tìm nguyên nhân → sửa | `bug` | `src/`, `tests/`, `docs/specs/unit-test/`, file BUG | Không tái hiện được |
| `reviewer` | Review theo checklist | `pham_vi`, `ma` | **không ghi gì** | — |
| `doc-writer` | CHANGELOG, tài liệu bàn giao, xuất Excel khi release | `muc_dich` | `CHANGELOG.md`, `docs/handover/`, `releases/vX.Y.Z/` | — |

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

## 7. Version và tag

Dự án có **hai dòng version độc lập**:

| | Thiết kế | Phần mềm |
|---|---|---|
| Gồm | `requirement.md`, `design/`, `data/`, `.docx`, `.pptx` | Code, test, tài liệu bàn giao |
| Lịch sử | `docs/DESIGN-CHANGELOG.md` (Thêm / Sửa / Bỏ) | `CHANGELOG.md` (Added / Changed / Fixed) |
| Tag | `design-v1.0`, `design-v1.1` | `v1.0.0`, `v1.0.1` |
| Bản chốt | `releases/design-v1.1_2026-12-20/` | `releases/v1.0.0/` |
| Skill | `design-handoff`, `design-update` | `release-handover` |

Cách đánh số:
- **Thiết kế:** X.0 khi đổi phạm vi lớn; X.Y khi thêm hoặc sửa yêu cầu, màn hình; X.Y.Z khi chỉ sửa câu chữ hoặc số liệu mẫu.
- **Phần mềm:** SemVer. MAJOR khi phá tương thích, MINOR khi thêm tính năng, PATCH khi sửa lỗi.

Thường thì `design-v1.1` được chốt trước, rồi code xong mới ra `v1.1.0`.
Claude không tự tạo tag hay push. Bạn phải nói "chốt" hoặc "release" thì mới có tag.

---

## 8. Git: branch và commit

| Việc | Branch | Commit |
|---|---|---|
| Tính năng | `feat/REQ-012-dang-nhap-otp` | `feat(auth): đăng nhập bằng OTP [REQ-012]` |
| Sửa lỗi | `fix/BUG-007-otp-het-han` | `fix(auth): OTP hết hạn sớm [BUG-007] [REQ-012]` |
| Lỗi gấp trên production | `hotfix/BUG-009-…` (tách từ tag đang chạy) | `fix(...): … [BUG-009]` |
| Thiết kế | (tuỳ) | `docs(design): lọc theo sân [REQ-014]` · `docs(design): chốt design-v1.1 — …` |
| Việc chung | | `chore: …`, `docs: …`, `ci: …`, `build: …`, `style: …`, `test: …` (không cần mã) |

- Không commit thẳng vào `main`. Mọi thay đổi vào `main` đều đi qua PR dùng mẫu `.github/pull_request_template.md`.
- Commit do Claude tạo có dòng `Co-Authored-By: Claude`, nên biết được commit nào do AI làm.

---

## 9. Chốt chặn tự động

| Chốt | Chạy khi | Chặn gì |
|---|---|---|
| `.claude/hooks/check-commit-msg.py` | Claude chạy `git commit -m` | Message thiếu `REQ-NNN`/`BUG-NNN` (trừ các kiểu chore/docs/ci/build/style/test) |
| `.githooks/commit-msg` | Bất kỳ ai commit (cần `core.hooksPath`) | Như trên |
| `.claude/settings.json` | Claude chạy `git push`, `git tag`, `git merge` | Luôn phải hỏi bạn trước |
| `scripts/trace.py --check` | Cuối mỗi task, mỗi lần sửa lỗi, khi release | REQ đã duyệt chưa có test, BUG đã sửa chưa có test hồi quy, tham chiếu SCR/ADR/REQ không tồn tại |
| `.github/workflows/trace.yml` | Mỗi PR và mỗi lần push vào `main` | `trace.py --check`, và message của mọi commit trong PR |
| Skill `implement-task` | Mỗi task | Review còn mục CHẶN sau 3 vòng → dừng và hỏi bạn |

---

## 10. Truy vết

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
git show design-v1.0:docs/requirement.md                # xem tài liệu bản cũ
```

Muốn biết **vì sao** một việc được làm như vậy:

| Câu hỏi | Xem ở đâu |
|---|---|
| Khách hàng yêu cầu gì, khi nào, ai yêu cầu | File REQ: trường `source` và bảng "Lịch sử" |
| Vì sao chọn công nghệ hoặc cách làm này | ADR (`adrs:` trong REQ) |
| Lỗi do đâu, sửa thế nào | File BUG: mục "Nguyên nhân gốc" và "Cách sửa" |
| Bản gửi khách ngày đó trông thế nào | `releases/design-vX.Y_<ngày>/` |
| Agent đã kết luận gì khi review | Mô tả PR (dán 5 dòng đầu báo cáo) |

---

## 11. Tuỳ chỉnh khi dùng cho dự án thật

**Bắt buộc:**
- [ ] `CLAUDE.md`: điền tên dự án, mục tiêu, công nghệ, lệnh build và test.
- [ ] Xoá các file ví dụ:
  - `docs/requirements/REQ-001-dang-nhap.md`
  - `design/pages/SCR-001-dang-nhap.md`
  - `docs/adr/ADR-001-ghi-lai-quyet-dinh-bang-adr.md` (hoặc giữ lại, vì đây là quyết định thật cho dự án)
  - `docs/bugs/BUG-001-*.md`
  - `tests/REQ-001.example.test.md`
  - dòng TASK-001 trong `docs/plan.md`
- [ ] Chạy `python3 scripts/trace.py`.
- [ ] `.github/workflows/trace.yml`: bỏ comment bước "Test" và điền lệnh test.

**Tuỳ chọn:**
- `scripts/trace.py`: thêm thư mục test vào `TEST_DIRS` hoặc đuôi file vào `CODE_EXT` nếu ngôn ngữ của bạn chưa có.
- `.claude/settings.json`: thêm lệnh build và test vào `allow` để Claude không phải hỏi mỗi lần.
- Thêm agent mới: tạo `.claude/agents/<tên>.md` theo khuôn của `docs/agents-io.md`, rồi thêm một dòng vào bảng ở mục 6.
- Thêm skill mới: tạo `.claude/skills/<tên>/SKILL.md`. Trường `description` phải chứa những câu người dùng hay nói thì Claude mới tự gọi đúng lúc.

---

## 12. Công cụ cần có

| Công cụ | Dùng cho | Bắt buộc? |
|---|---|---|
| Git, Python 3 | Hook, `trace.py`, script version thiết kế | Có |
| Claude Code (desktop app hoặc CLI) | Chạy skill và agent | Có |
| Python `openpyxl`, `pyyaml`, `pillow` | Xuất 9 file Excel (`scripts/office/build_xlsx.py`) | Khi xuất Excel; CI tự cài |
| Node.js + `docx`, `pptxgenjs` | Xuất `.docx`/`.pptx` trong skill thiết kế | Khi làm tài liệu thiết kế |
| Python Pillow (numpy tuỳ chọn) | Tạo nền slide | Khi làm `.pptx` |
| Chrome hoặc Chromium | Chụp màn hình thiết kế (`capture.sh`) | Khi làm tài liệu thiết kế |
| LibreOffice, `pdftoppm` | Render `.docx`/`.pptx`/`.xlsx` để kiểm tra | Khi xuất tài liệu Office |
| GitHub (Actions) | Chạy CI | Không, mọi thứ chạy được ở máy |

Cài một lần (chi tiết: `scripts/office/README.md`):

```bash
python3 -m pip install --user -r scripts/office/requirements.txt
```

```bash
npm install --prefix scripts/office docx pptxgenjs
```

Rồi chạy script Node với `NODE_PATH=scripts/office/node_modules`.

---

## 13. Câu hỏi thường gặp

**Có bắt buộc dùng GitHub không?**
Không. Git cục bộ đủ để có lịch sử, tag và truy vết. GitHub chỉ thêm CI và PR. Nếu không push lên đâu, hãy nhớ sao lưu cả thư mục, kể cả `.git`.

**`docs/requirement.md` và `docs/requirements/REQ-*.md` khác nhau thế nào?**
`requirement.md` là tài liệu tổng hợp để đọc và gửi khách (xuất ra `.docx`/`.pptx`), viết theo màn hình.
`REQ-*.md` là từng yêu cầu tách lẻ có tiêu chí chấp nhận, dùng làm đầu vào cho test, task và truy vết.
Mỗi chức năng trong `requirement.md` mang mã `[REQ-NNN]` trỏ tới file REQ tương ứng.

**Claude quên quy tắc thì sao?**
Những quy tắc quan trọng không dựa vào trí nhớ: hook chặn commit sai, CI chặn PR thiếu test, `settings.json` bắt hỏi trước khi push, tag hay merge.
`CLAUDE.md` được đọc lại ở đầu mỗi phiên.

**Muốn làm nhanh, bỏ bớt bước được không?**
Được. Các skill là quy trình mặc định, không phải bắt buộc. Bạn có thể nói *"sửa nhanh chỗ này, không cần review"*.
Dù vậy, hook và CI vẫn chạy: commit vẫn cần mã, REQ đã duyệt vẫn cần test.

**Vì sao skill thiết kế trong repo khác tên với skill cá nhân?**
Khi trùng tên, Claude Code ưu tiên skill cá nhân (`~/.claude/skills`) hơn skill của dự án. Đặt tên khác thì bản đã chỉnh cho dự án mới thực sự được dùng.
Bản cá nhân vẫn còn để dùng cho các dự án khác.

**Lịch sử trò chuyện với Claude có cần lưu không?**
Không. Những gì cần giữ đã nằm trong file: câu hỏi và câu trả lời ở bảng "Lịch sử" của REQ, quyết định ở ADR, nguyên nhân lỗi ở BUG, kết luận review ở PR.
