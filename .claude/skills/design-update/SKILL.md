---
name: design-update
description: (Bản của dự án — theo docs/conventions.md, tag design-vX.Y, đồng bộ REQ) Cập nhật bộ tài liệu thiết kế đã có (requirement .md/.docx/.pptx, thiết kế, dữ liệu mẫu, ảnh chụp, CLAUDE.md) khi thiết kế hoặc yêu cầu thay đổi, ghi docs/DESIGN-CHANGELOG.md và chốt version thiết kế mới (tag design-vX.Y, thư mục releases/design-vX.Y_<ngày>/). Dùng skill này mỗi khi người dùng nói "cập nhật tài liệu", "update requirement", "đồng bộ tài liệu với thiết kế mới", "chốt version 1.1", "ra bản mới", "tăng version", "ghi changelog", "so sánh version 1.0 và 1.1", "version trước khác gì" — hoặc khi vừa sửa màn hình/canvas trong dự án, kể cả khi họ không nói chữ "version". Không dùng cho release phần mềm (đó là release-handover).
---

# Cập nhật tài liệu & chốt version thiết kế

> **Bản của dự án.** Chép từ skill cá nhân `design-doc-update` và chỉnh cho khớp `docs/conventions.md`:
> lịch sử ở `docs/DESIGN-CHANGELOG.md`, tag `design-vX.Y`, bản chốt `releases/design-vX.Y_<ngày>/`,
> thay đổi hành vi phải đồng bộ cả file `REQ-NNN`, commit theo hook của repo.
> Trong repo này luôn dùng skill này, không dùng `design-doc-update` cá nhân.

Dùng cho dự án đã có bộ tài liệu theo cấu trúc dưới (do skill `design-handoff` tạo). Mục tiêu: mọi thay đổi thiết kế đi tới đủ mọi nơi liên quan, được ghi lại bằng lời, và mỗi version có một bản chốt không đổi để mở lại hay gửi người khác.

```
CLAUDE.md  README.md  .gitignore
docs/requirement.md   docs/DESIGN-CHANGELOG.md   (docs/deck.json nếu có)
docs/requirements/REQ-*.md
design/pages/SCR-NNN-*  design/system/  design/screenshots/SCR-NNN-*.png
data/*.json
releases/design-vX.Y_<yyyy-mm-dd>/   bản chốt — không sửa
```

Nguồn (`docs/`, `design/`, `data/`) chỉ có một bản mới nhất; lịch sử do Git giữ. Nếu chưa có `docs/DESIGN-CHANGELOG.md` hoặc chưa có tag `design-v*`, làm theo `references/bootstrap.md` (tương đương giai đoạn 6 của `design-handoff`) trước.

Giao tiếp bằng ngôn ngữ của người dùng. Họ có thể không quen Git: tự chạy lệnh, chỉ báo kết quả bằng lời.

## Bước 0 — Xem trạng thái

```bash
python3 <skill>/scripts/release_status.py <dự-án>
```

Script in ra: version hiện tại (tag mới nhất), số commit từ tag đó, file chưa commit, các dòng trong `[Chưa phát hành]`, bản chốt mới nhất trong `releases/`, nhánh hiện tại. Dùng nó để biết đang ở đâu trước khi làm gì.

## Bước 1 — Xác định cái gì đã đổi

Nguồn thay đổi thường là một trong ba:

1. **Thiết kế trên canvas / artifact đã sửa** (bởi Claude hoặc người dùng sửa tay): đọc bản mới nhất của từng màn hình và Design System từ nguồn, ghi đè vào `design/pages/` và `design/system/`, rồi `git diff --stat` + đọc diff để biết đổi gì. Đừng tin bản sao cũ trên máy.
2. **Người dùng mô tả thay đổi yêu cầu** ("thêm bộ lọc theo sân", "bỏ màn hình X"): làm thay đổi đó ở thiết kế trước nếu cần, rồi đi tiếp.
3. **Đã sửa file trong dự án nhưng chưa ghi lại**: `git diff` từ commit cuối / tag cuối.

Viết ra cho mình một danh sách thay đổi bằng lời (màn hình nào, hành vi nào, dữ liệu nào) — danh sách này dẫn mọi bước sau.

## Bước 2 — Lan thay đổi tới mọi nơi liên quan

Đi qua bảng này cho từng thay đổi; bỏ qua dòng không liên quan:

| Nơi | Khi nào phải sửa |
|---|---|
| `docs/requirement.md` (Word — phần chung) | Đổi phạm vi, vai trò, quy định chung, phi chức năng, Design System, việc còn mở; thêm/bỏ dòng ở danh sách chức năng tổng quan. Không ghi chi tiết màn hình ở đây. |
| `docs/specs/basic-design.yml` (Excel Thiết kế cơ bản) | Mọi thay đổi màn hình: item, sự kiện, chuyển màn hình, message. Đọc lại mã màn hình để viết đúng nhãn, cột, bộ lọc. Màn hình mới mã `SCR-NNN` mới; luồng đổi → sửa `transitions` (Sơ đồ màn hình vẽ lại tự động). Message thêm/đổi ở `docs/specs/messages.yml`. Kiểm tra bằng `python3 scripts/office/build_xlsx.py basic-design --check`. |
| `docs/requirements/REQ-*.md` | Mọi thay đổi hành vi. Gọi agent `requirement-analyst` với `loai: thay-doi` (REQ đã có) hoặc `loai: moi` (chức năng mới). REQ `approved` bị đổi phải được người dùng duyệt lại. REQ bị bỏ → `deprecated`, không xoá. |
| `design/pages/`, `design/screenshots/` | Màn hình mới đặt tên `SCR-NNN-slug.*`; màn hình bỏ thì xoá file và ghi "Bỏ SCR-NNN" trong CHANGELOG. |
| `api/openapi.yml`, ADR | Thay đổi kéo theo API hoặc quyết định kỹ thuật mới → đề xuất gọi agent `architect`. |
| `data/*.json` + `data/README.md` | Dữ liệu trong màn hình đổi. Trích lại bằng script (cách làm trong `references/checklist.md`), không sửa tay từng số. |
| `design/screenshots/` | Màn hình đổi giao diện. Chụp lại đúng trạng thái (popup mở…), giữ tên file cũ để Git thấy là "sửa". |
| `CLAUDE.md` (mục `## Thiết kế`) | Đổi quy ước giao diện, thêm/bớt nguồn sự thật, mâu thuẫn dữ liệu mới hoặc đã giải quyết. Chỉ sửa trong mục này. |
| `README.md` | Thêm/bớt thư mục. |
| `docs/deck.json` | Slide nào nói về phần đã đổi (nếu dự án lưu file này). |

Sau đó chạy `python3 scripts/trace.py --check` (SCR/REQ được tham chiếu phải tồn tại) và **rà soát nhất quán** trong `references/checklist.md` (link tới màn hình đã bỏ, cùng đối tượng khác trạng thái giữa các trang, thứ–ngày, tổng khớp chi tiết). Thay đổi thường làm lệch chỗ khác — đây là lúc bắt.

Nếu thay đổi nằm trên canvas/artifact mà phải sửa cả bản trên đó (vd. đồng bộ dữ liệu giữa các trang), đọc bản đang chạy trước khi sửa và đăng với version cơ sở đúng.

## Bước 3 — Ghi CHANGELOG và commit

- Thêm dòng vào `## [Chưa phát hành]` của `docs/DESIGN-CHANGELOG.md` dưới `### Thêm` / `### Sửa` / `### Bỏ`. Một dòng một thay đổi người dùng thấy được, viết bằng lời của họ, kèm mã ("Lịch thi đấu: lọc theo sân [SCR-003] [REQ-014]"), không liệt kê tên file.
- Giữ nguyên dòng giữ chỗ "(ghi các thay đổi đang làm ở đây…)"; script chốt version tự bỏ qua nó.
- Commit nhỏ theo quy ước repo (hook chặn commit thiếu mã): `docs(design): <mô tả> [REQ-NNN]`, kết thúc bằng dòng ghi công nếu phiên có quy định.
- Nếu đang ở nhánh phụ, hỏi người dùng có gộp vào `main` không trước khi chốt version.

Thường dừng ở đây. Chỉ chốt version khi người dùng yêu cầu.

## Bước 4 — Chốt version (khi người dùng nói "chốt", "ra bản", "tăng version")

1. **Chọn số.** X.0 đổi phạm vi lớn (giai đoạn/vai trò mới); X.Y thêm/sửa yêu cầu, màn hình, hành vi; X.Y.Z chỉ sửa câu chữ, số liệu mẫu. Nhìn `[Chưa phát hành]` để đề xuất; nếu người dùng đã nói số thì dùng số đó.
2. **Chạy script chốt:**
   ```bash
   python3 <skill>/scripts/bump_version.py <dự-án> X.Y [--date yyyy-mm-dd] [--dry-run]
   ```
   Script: kiểm tra tag/thư mục chưa tồn tại và `[Chưa phát hành]` có nội dung; đổi dòng "Phiên bản … · dd/mm/yyyy" trong `requirement.md`; đổi `[Chưa phát hành]` thành `[X.Y] — ngày` và thêm mục trống mới; tạo `releases/design-vX.Y_<ngày>/` với bản `.md` (`<Tên>_vX.Y.md`, lấy tên theo bản chốt trước) và `screenshots/`. In ra các lệnh tiếp theo. Chạy `--dry-run` trước nếu không chắc.
3. **Xuất Word, PowerPoint và Excel Thiết kế cơ bản** vào thư mục vừa tạo, theo đúng lệnh script in ra (chi tiết: skill `office-docs`):
   - `node <skill>/scripts/md2docx.js docs/requirement.md releases/…/<Tên>_vX.Y.docx [--accent RRGGBB]`
   - PowerPoint: sửa `docs/deck.json` (nếu chưa có, dựng theo `references/deck-spec.md` từ bản `.pptx` trước — đọc text slide cũ để giữ cấu trúc), rồi `node <skill>/scripts/build_deck.js docs/deck.json releases/…/<Tên>_vX.Y.pptx`.
   - `python3 scripts/office/build_xlsx.py basic-design --version X.Y --outdir releases/…/`
   - Nếu `require` lỗi: `npm install --prefix scripts/office docx pptxgenjs`, chạy với `NODE_PATH=scripts/office/node_modules`. Thiếu `openpyxl`: xem `scripts/office/README.md`.
4. **Kiểm tra bằng mắt:** chuyển `.docx`/`.pptx`/`.xlsx` sang PDF (LibreOffice), xuất ảnh, xem mọi trang có thay đổi. Chú ý chữ tràn, ảnh đè chữ, bảng vỡ trang.
5. **Commit + tag:** `git add -A`, commit `docs(design): chốt design-vX.Y — <tóm tắt>`, `git tag -a design-vX.Y -m "Thiết kế X.Y — <ngày>"`. Không push nếu người dùng chưa bảo.
6. **Báo người dùng:** các thay đổi chính (từ CHANGELOG), đường dẫn thư mục bản chốt, đã kiểm tra gì. Gửi file `.docx`/`.pptx` nếu có công cụ gửi file.

## So sánh / xem lại version cũ

- Danh sách: `git tag -n -l 'design-v*'`. Thay đổi giữa hai bản: đọc mục DESIGN-CHANGELOG của các version ở giữa trước; cần chi tiết thì `git diff design-vA design-vB -- docs/requirement.md` và **tóm tắt bằng lời** (mục nào thêm, câu nào đổi nghĩa), không dán diff.
- Mở bản cũ: file trong `releases/design-vX.Y_…/`, hoặc `git show design-vX.Y:docs/requirement.md`. Không `checkout` làm đổi thư mục làm việc của người dùng trừ khi họ muốn.
- Quay lại bản cũ cho một phần: chép nội dung cần lấy lại vào nguồn hiện tại, ghi vào `[Chưa phát hành]` ("Khôi phục …"). Không xóa tag, không sửa `releases/`.

## Nguyên tắc

- Không sửa gì trong `releases/` đã có — đó là bản đã gửi đi.
- Không thêm/bỏ remote; không push nếu người dùng chưa bảo.
- Không tạo tag `vX.Y.Z` — đó là tag phần mềm của skill `release-handover`.
- Không đưa ảnh người thật / logo / địa điểm có thật vào dự án; thư mục xem thử nằm trong `.gitignore`.
- Báo rõ cái gì đã kiểm, cái gì chưa (vd. chưa mở canvas xem tận mắt).
