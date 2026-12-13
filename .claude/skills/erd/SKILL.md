---
name: erd
description: Vẽ sơ đồ quan hệ thực thể (ERD) của cơ sở dữ liệu thành ảnh PNG/SVG từ docs/specs/db.yml, chạy trên mọi máy chỉ cần Python 3 (không cần Graphviz, Mermaid hay trình duyệt). Dùng khi người dùng nói "vẽ ERD", "sơ đồ CSDL", "sơ đồ quan hệ", "database diagram", "ER diagram", "thêm bảng", "đổi khoá ngoại", "xem quan hệ giữa các bảng", hoặc khi cần ảnh ERD cho tài liệu (Excel ERD, Word, slide). Cũng dùng để dựng db.yml từ file SQL/migration hay entity có sẵn rồi vẽ.
---

# Vẽ ERD

Script `scripts/draw_erd.py` (trong thư mục skill này) đọc `docs/specs/db.yml` và tự vẽ: xếp bảng, nối khoá ngoại bằng ký hiệu chân chim, gom bảng theo nhóm. Cùng một nguồn còn xuất ra Excel ERD (skill `office-docs`), nên ảnh và tài liệu luôn khớp nhau.

**Chạy được ở đâu:** Linux, Windows, macOS có Python 3.8+.
- PNG cần `pyyaml` + `pillow` (đã có trong `scripts/office/requirements.txt`).
- SVG chỉ cần `pyyaml`.
- Font tự tìm DejaVu Sans / Arial / Liberation / Noto / Segoe. Không có font nào → vẫn vẽ nhưng cảnh báo có thể mất dấu tiếng Việt; chỉ định bằng `--font <file.ttf>` hoặc biến `ERD_FONT`.

## Các bước

### 1. Có nguồn `docs/specs/db.yml`

Đã có → sang bước 2. Chưa có, hoặc người dùng đưa SQL (`CREATE TABLE`), migration (Flyway, Liquibase), entity (JPA, Prisma, Django model…) → đọc và viết lại thành `db.yml` theo khuôn:

```yaml
tables:
  - name: orders                  # tên vật lý
    logical: Đơn hàng             # tên hiển thị trên sơ đồ
    group: Bán hàng               # nhóm nghiệp vụ → khung trên sơ đồ (tuỳ chọn)
    description: …
    req: [REQ-012]
    columns:
      - {name: id, logical: Mã đơn, type: BIGINT, pk: true, nullable: false}
      - {name: user_id, type: BIGINT, nullable: false, fk: {table: users, column: id, on_delete: RESTRICT}}
    indexes:
      - {name: ix_orders_user, columns: [user_id]}
```

Quy tắc quan hệ (script tự suy ra, không khai báo riêng):

| Khai báo trên cột FK | Đầu bảng cha | Đầu bảng con |
|---|---|---|
| `nullable: false` | `\|\|` đúng một | `o<` không hoặc nhiều |
| `nullable: true` (hoặc bỏ trống) | `o\|` không hoặc một | `o<` không hoặc nhiều |
| thêm `unique: true` | như trên | `o\|` không hoặc một (quan hệ 1-1) |

Bảng nối nhiều-nhiều: một bảng có hai cột vừa `pk: true` vừa `fk`. Tự tham chiếu (cây danh mục): `fk.table` là chính bảng đó.

### 2. Vẽ

```bash
python3 .claude/skills/erd/scripts/draw_erd.py docs/specs/db.yml -o build/docs/erd.png --svg build/docs/erd.svg
```

| Tuỳ chọn | Dùng khi |
|---|---|
| `--group "<nhóm>"` | CSDL lớn: mỗi nhóm nghiệp vụ một ảnh |
| `--tables a,b,c` | Chỉ vẽ phần liên quan một chức năng (vd. bảng của REQ đang làm) |
| `--scale 3` | Ảnh nét hơn để in khổ lớn |
| `--svg` | Ảnh vector cho Word/web, phóng không vỡ |

Ảnh nằm trong `build/` (không vào Git). Ảnh đi kèm bản phát hành do `build_xlsx.py erd` xuất vào `releases/…` cùng file Excel.

### 3. Xem ảnh trước khi đưa người dùng

Mở PNG và kiểm tra: đủ bảng, đường nối đúng cặp cột, ký hiệu đúng hai đầu, chữ không bị cắt, không có đường đè lên nhau khó đọc. Script in cảnh báo (FK trỏ tới bảng/cột không có, thiếu font, thiếu Pillow) → sửa `db.yml` hoặc báo người dùng.

Sơ đồ rối (nhiều hơn ~15 bảng một nhóm, đường cắt nhau nhiều): gán `group` cho bảng rồi vẽ từng nhóm bằng `--group`; Excel ERD vẫn có toàn bộ.

### 4. Đưa vào tài liệu

- Excel ERD: `python3 scripts/office/build_xlsx.py erd` — dùng chính script này, sheet ERD có ảnh, kèm `.png` cùng tên.
- Word/slide: chèn file `.png` (hoặc `.svg`).
- Đổi CSDL sau khi phát hành: sửa `db.yml`, viết migration, ghi `history` trong `db.yml`, commit `feat(db): … [REQ-NNN]`.

## Điều kiện dừng
- Nguồn người dùng đưa (SQL, entity) mâu thuẫn hoặc thiếu kiểu dữ liệu, khoá chính → liệt kê chỗ thiếu, hỏi người dùng; không tự bịa cột.
- Thiếu PyYAML → hướng dẫn `python3 -m pip install --user pyyaml pillow`; không tự cài vào hệ thống khi chưa hỏi.
