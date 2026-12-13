---
name: design-handoff
description: (Bản của dự án — theo docs/conventions.md, mã SCR/REQ, tag design-vX.Y) Quy trình trọn gói từ ý tưởng website/app đến bộ tài liệu bàn giao cho lập trình — dựng Design System, thiết kế các màn hình mẫu (prototype) có tương tác, rồi xuất tài liệu yêu cầu (Markdown, Word .docx, PowerPoint .pptx) và thư mục bàn giao (CLAUDE.md, dữ liệu mẫu JSON, ảnh chụp màn hình) để Claude code theo thiết kế. Dùng skill này khi người dùng muốn thiết kế một website/ứng dụng/dashboard mới, dựng mẫu giao diện, viết requirement / tài liệu yêu cầu / spec / PRD từ bản thiết kế, làm slide trình bày thiết kế, hoặc chuẩn bị "input để Claude code theo design" — kể cả khi họ chỉ nói "tôi muốn thiết kế một website quản lý …", "tổng hợp thành file md/docx/ppt làm requirement", "design handoff", "turn this design into a spec", "prepare docs so Claude can build this". Chốt version thiết kế và cập nhật tài liệu sau v1.0 do skill design-update lo.
---

# Design → Tài liệu → Bàn giao cho code

> **Bản của dự án.** Chép từ skill cá nhân `design-to-handoff` và chỉnh cho khớp `docs/conventions.md`:
> màn hình có mã `SCR-NNN`, chức năng có mã `REQ-NNN`, lịch sử thiết kế ở `docs/DESIGN-CHANGELOG.md`,
> tag `design-vX.Y`, bản chốt ở `releases/design-vX.Y_<ngày>/`, commit theo hook của repo.
> Trong repo này luôn dùng skill này, không dùng `design-to-handoff` cá nhân.

Skill này gói lại một quy trình đã chạy thành công: từ một brief vài dòng, dựng Design System và các màn hình mẫu, lặp với người dùng đến khi ưng, rồi biến thành tài liệu yêu cầu và một thư mục mà một phiên Claude khác có thể mở ra và code đúng theo thiết kế.

Giao tiếp bằng ngôn ngữ của người dùng (thường là tiếng Việt). Các file mẫu trong skill viết bằng tiếng Việt; dịch nếu dự án dùng ngôn ngữ khác.

## Tổng quan 6 giai đoạn

| # | Giai đoạn | Đầu ra | Khi nào dừng |
|---|---|---|---|
| 1 | Nhận brief | Tóm tắt giả định 1 dòng | Có chủ đề là bắt đầu |
| 2 | Design System | Token màu/chữ, thành phần | Người dùng ưng bảng màu và phong cách |
| 3 | Màn hình mẫu | Các màn hình có tương tác | Người dùng nói "oke tạm thời vậy" |
| 4 | Tài liệu yêu cầu | `.md`, `.docx`, `.pptx` | Đã render và xem từng trang/slide |
| 5 | Gói bàn giao | Thư mục dự án + `CLAUDE.md` | JSON hợp lệ, tham chiếu khớp |
| 6 | Chốt v1.0 thiết kế | `docs/DESIGN-CHANGELOG.md`, `releases/design-v1.0_<ngày>/`, tag `design-v1.0` | Người dùng nói chốt; đã commit và tag |

Người dùng có thể vào ở bất kỳ giai đoạn nào (ví dụ đã có thiết kế, chỉ cần tài liệu): xác định họ đang ở đâu và bắt đầu từ đó.

## Giai đoạn 1 — Nhận brief

Lấy từ lời người dùng những thứ sau; thiếu thì tự chọn mặc định hợp lý và nói ra trong một dòng, đừng hỏi dồn:

- Lĩnh vực và mục đích (vd. quản lý CLB bóng đá cho người hâm mộ).
- Danh sách màn hình và chức năng chính (lịch, bộ lọc, bảng xếp hạng…).
- Vai trò người dùng, và vai trò nào làm trước.
- Ngôn ngữ giao diện.
- Bảng màu, phong cách (vd. trắng/đỏ/đen, futuristic, nhiều gradient).
- Ảnh nào do quản trị thay (ảnh nền, logo, ảnh người…).

Chỉ hỏi trước khi làm nếu không có chủ đề nào. Còn lại cứ dựng cho người dùng thấy, rồi chỉnh.

## Giai đoạn 2 — Design System

- Nếu phiên có loại artifact "Design System" (hoặc công cụ tương đương), dùng nó; nếu không, viết `tokens.css` + một trang xem mẫu.
- Token tối thiểu: màu thương hiệu (6–8 sắc của màu chính + nền + chữ), font tiêu đề / nội dung / ngôn ngữ đặc biệt (vd. Noto Sans JP), bo góc, bóng, khoảng cách.
- Kiểm tra font hiển thị đủ dấu của mọi ngôn ngữ được yêu cầu.
- Khi người dùng nói màu "ngả cam", "chưa đủ đỏ"…: dịch hue về đúng sắc, đừng chỉ tăng độ bão hòa. Cập nhật token để mọi màn hình đổi theo.

## Giai đoạn 3 — Màn hình mẫu

Dùng canvas thiết kế nếu phiên có; nếu không, mỗi màn hình là một file HTML độc lập dùng chung `tokens.css`.

**Mã màn hình:** mỗi màn hình một mã `SCR-NNN` (tiếp theo mã lớn nhất đang có, không dùng lại). Tên file `design/pages/SCR-NNN-slug.html`, ảnh chụp `design/screenshots/SCR-NNN-slug.png`. Đọc `references/screens.md` trước khi dựng — trong đó có các bài học đã trả giá: popup rê chuột, khung ảnh trong danh sách lặp, chiều cao khu đầu trang, kiểm tra bằng ảnh chụp.

Nguyên tắc chính:

- **Một màn hình một lần, cho người dùng xem sớm.** Người dùng phản hồi theo cảm giác ("đơn điệu", "không đặc sắc"); trả lời bằng thay đổi thị giác rõ rệt (gradient, ảnh tách nền, chữ số lớn dạng viền, kính mờ), không phải chỉnh lặt vặt.
- **Đọc lại file mới nhất trước mỗi lần sửa** — người dùng có thể đã sửa tay trên canvas.
- **Một nguồn dữ liệu.** Cùng một trận/sản phẩm/người xuất hiện ở nhiều màn hình thì dữ liệu phải giống nhau. Khi sửa một chỗ, tìm và sửa mọi chỗ khác (`grep` tên đối tượng trên tất cả màn hình).
- **Ảnh thật chỉ để xem thử.** Nếu người dùng đưa ảnh người thật, logo hay địa điểm có thật để "xem thử", chỉ dùng trong bản xem thử cục bộ; không đăng lên canvas/artifact và không đưa vào gói bàn giao.
- **Xác minh trước khi báo xong:** chạy logic, render tĩnh, chụp màn hình và nhìn. Nói rõ cái gì đã kiểm, cái gì chưa (vd. "chưa rê chuột thử trên canvas").

## Giai đoạn 4 — Tài liệu yêu cầu

Chỉ bắt đầu khi người dùng cho là thiết kế tạm ổn. Trước khi viết, **làm một lượt rà soát nhất quán** (`references/screens.md`, mục cuối): link tới màn hình đã bỏ, dữ liệu lệch giữa các trang, trạng thái "trực tiếp" mâu thuẫn với lịch… Sửa những gì người dùng đã đồng ý; còn lại ghi vào mục "Việc còn mở".

Bộ tài liệu thiết kế gồm **3 file Office** (xem skill `office-docs`): Word yêu cầu tổng quan **phần chung**, PPT thiết kế, Excel Thiết kế cơ bản. Chi tiết từng màn hình **không** viết trong Word mà ở nguồn của Excel.

1. **Markdown phần chung** — `docs/requirement.md` theo mẫu `assets/requirement-template.md`: mục tiêu, phạm vi, vai trò, danh sách chức năng tổng quan (mã `REQ-NNN` + `SCR-NNN`, mã tiếp theo trong `docs/requirements/`), quy định chung cho mọi màn hình, phi chức năng, Design System, thuật ngữ. Viết từ những gì thực sự có trong thiết kế. Mọi con số giả lập phải ghi là giả lập.
1b. **Nguồn Thiết kế cơ bản và Sơ đồ màn hình** — `docs/specs/basic-design.yml` (mỗi màn hình thêm `group`, màn hình đầu tiên `entry: true`; mọi chuyển màn hình vào `transitions`): mỗi màn hình `SCR-NNN` với item (tên, loại, I/O, bắt buộc, định dạng, kiểm tra), sự kiện (xử lý, API, mã message, REQ), chuyển màn hình. Nội dung message viết ở `docs/specs/messages.yml` (dùng lại message chung 0xx nếu đã có). Đọc lại mã màn hình để lấy đúng nhãn, cột, bộ lọc thay vì nhớ. Bảng CSDL nếu đã biết → `docs/specs/db.yml` (xuất riêng thành Excel ERD; xem skill `office-docs`). Kiểm tra: `python3 scripts/office/build_xlsx.py basic-design --check`.
2. **Word** — `node scripts/md2docx.js input.md output.docx`. Script đọc Markdown (tiêu đề `#`/`##`/`###`, gạch đầu dòng 2 cấp, bảng `|`, chữ **đậm**) và tạo file có mục lục, chân trang đánh số. Màu nhấn đổi bằng `--accent RRGGBB`.
3. **Ảnh chụp màn hình** — `bash scripts/capture.sh page.html out.png [width] [height]` (Chrome headless, tỉ lệ 1.5×). Chụp cả trạng thái popup đang mở; cắt vùng cần cho slide bằng Pillow.
4. **PowerPoint** — viết `deck.json` theo `references/deck-spec.md`, tạo nền gradient bằng `python3 scripts/make_backgrounds.py outdir --color RRGGBB`, rồi `node scripts/build_deck.js deck.json output.pptx`. Khoảng 10–12 slide: mở đầu → phạm vi → vai trò → Design System → mỗi màn hình một slide có ảnh → thành phần chung → dữ liệu mẫu → việc còn mở.
5. **QA bắt buộc:** chuyển `.docx`/`.pptx` sang PDF (LibreOffice), xuất ảnh, xem từng trang. Lỗi hay gặp: tiêu đề dài bị chồng dòng, hàng bảng vỡ qua trang, gạch đầu dòng mất khi một mục có nhiều đoạn định dạng, ảnh đè chữ. Nếu có skill `docx`/`pptx` trong phiên, theo hướng dẫn QA của chúng.

5b. **Excel Thiết kế cơ bản và Sơ đồ màn hình** — `python3 scripts/office/build_xlsx.py basic-design --outdir <thư mục>` và `... screen-flow --outdir <thư mục>` (sơ đồ dùng ảnh ở `design/screenshots/` — chụp trước bước này); render và xem như bước 5.

Gửi người dùng cả ba file Office (.docx, .pptx, .xlsx); nếu Word hỏi cập nhật trường thì chọn Yes để mục lục có số trang.

6. **Tách REQ** — gọi agent `requirement-analyst` với `nguon: docs/requirement.md` (mục 5) và `docs/specs/basic-design.yml` (sự kiện), `loai: moi` để tạo `docs/requirements/REQ-NNN-*.md` (status `draft`) cho đúng các mã `[REQ-NNN]` đã ghi; trường `screens:` trỏ tới `SCR-NNN`. `requirement.md` là bản tổng hợp gửi khách hàng; các file REQ là nguồn cho test và truy vết. Người dùng duyệt REQ → `approved`. Chạy `python3 scripts/trace.py`.

## Giai đoạn 5 — Gói bàn giao cho code

Mục tiêu: một phiên Claude mới mở repo là code được, không cần đọc lại cuộc trò chuyện. Repo đã có khung (CLAUDE.md, quy ước, Git) — **bổ sung vào, không tạo lại**.

```
CLAUDE.md                  ĐÃ CÓ — chèn mục "## Thiết kế" từ assets/CLAUDE-design-section.md, không ghi đè
docs/requirement.md        tài liệu yêu cầu tổng hợp — bản đang làm
docs/requirements/REQ-*    yêu cầu tách lẻ (bước 6 giai đoạn 4)
docs/DESIGN-CHANGELOG.md   lịch sử thiết kế (mẫu: assets/CHANGELOG-template.md)
docs/deck.json             nguồn của file .pptx
design/pages/SCR-NNN-*     mã các màn hình, bản mới nhất
design/system/             token + CSS thành phần + mô tả thành phần
design/screenshots/        ảnh chụp SCR-NNN-*.png
data/*.json + README.md    dữ liệu mẫu tách khỏi màn hình
releases/design-vX.Y_<ngày>/  bản chốt: .md, .docx, .pptx (tên có _vX.Y) + ảnh chụp
```

Nguồn (`docs/`, `design/`, `data/`) chỉ có **một bản mới nhất**; file `.docx`/`.pptx` xuất ra nằm trong `releases/` theo từng version, không để ở chỗ khác.

- **Lấy bản mới nhất** của mọi màn hình và Design System từ nguồn (canvas/artifact), không dùng bản sao cũ trên máy.
- **Tách dữ liệu** khỏi mã màn hình ra JSON theo thực thể (vd. `teams`, `venues`, `matches`, `players`, `standings`), tham chiếu nhau bằng mã/khóa. Xem `references/data-extraction.md`. Kiểm tra: JSON đọc được, mọi tham chiếu trỏ tới đối tượng có thật, số tính ra (điểm, tổng) đúng.
- **CLAUDE.md:** chèn nội dung `assets/CLAUDE-design-section.md` thành mục `## Thiết kế` (thay mục cũ nếu đã có). Điền mục "Dự án" và "Công nghệ" ở đầu file nếu còn `<...>`. Ghi mâu thuẫn dữ liệu phát hiện khi tách vào mục "Mâu thuẫn dữ liệu đã biết" và hỏi người dùng có muốn sửa không.
- **Stack:** nếu người dùng chưa chọn, để `<...>` ở dòng "Công nghệ" và ghi rõ "hỏi trước khi dựng khung". Khi đưa lựa chọn, đề xuất 3–4 phương án kèm lý do ngắn, đừng tự quyết. Quyết định stack → agent `architect` ghi ADR.
- **Ảnh thật để xem thử** đặt trong `xem-thu/` (đã có trong `.gitignore`).

## Giai đoạn 6 — Chốt v1.0 thiết kế

Chỉ làm khi người dùng nói "chốt". Sau v1.0, mọi lần cập nhật và chốt tiếp theo do skill **`design-update`** của dự án lo. Quy ước chung trong `references/versioning.md`; tóm tắt:

- Repo **đã có Git** — không `git init`, không thêm/bỏ remote, không push nếu người dùng chưa bảo.
- Tạo `docs/DESIGN-CHANGELOG.md` từ `assets/CHANGELOG-template.md`, điền mục `[1.0]` (Thêm / Bỏ / Việc còn mở).
- Tạo `releases/design-v1.0_<ngày>/` với `.md`, `.docx`, `.pptx`, `_BasicDesign_v1.0.xlsx` (hậu tố `_v1.0`) và `screenshots/`.
- Commit theo quy ước repo (hook chặn commit thiếu mã): `docs(design): chốt design-v1.0 — <tóm tắt>`.
- Tag: `git tag -a design-v1.0 -m "Thiết kế 1.0 — <ngày>"`. Tag phần mềm `vX.Y.Z` là việc của skill `release-handover`, không dùng ở đây.
- Không sửa file trong `releases/` đã có.

## Công cụ cần cho các script

- Node: `docx`, `pptxgenjs` — nếu `require` lỗi, `npm install docx pptxgenjs` trong một thư mục tạm và chạy với `NODE_PATH=<thư mục>/node_modules`.
- Python 3 + Pillow (numpy nếu có thì tạo nền nhanh hơn).
- Chrome/Chromium cho `capture.sh`; LibreOffice + `pdftoppm` để render kiểm tra.

## Khi kết thúc mỗi giai đoạn

Báo ngắn gọn: làm gì, kiểm tra gì, chưa kiểm tra gì, link tới file/artifact. Chỉ hỏi một câu khi bước tiếp theo cần người dùng quyết định.
