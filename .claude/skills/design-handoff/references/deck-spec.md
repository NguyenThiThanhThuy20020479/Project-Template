# deck.json — đặc tả cho `scripts/build_deck.js`

Slide 16:9 (10 × 5.625 inch), nền tối có vầng sáng màu thương hiệu, tiêu đề Arial đậm, nội dung Calibri. Mỗi slide một thông điệp; tiêu đề là một câu nói lên điều đó (không chấm cuối).

```json
{
  "title": "Tên dự án — Tài liệu yêu cầu",
  "footer": "Tên dự án · Tài liệu yêu cầu",
  "backgrounds": "/abs/path/thu-muc-nen",
  "theme": { "accent": "F2142E", "accent2": "FF3B52", "accent3": "A00A22", "dark": "1A0406", "card": "2A2A33", "muted": "CFCFD6" },
  "slides": [ ... ]
}
```

`backgrounds` là thư mục do `make_backgrounds.py` tạo (`bg_title.png`, `bg_content.png`). Đường dẫn ảnh trong slide là tuyệt đối hoặc tương đối với `deck.json`.

Mỗi slide có `type`, `section` (tên nhóm trong PowerPoint) và `title` (trừ khi ghi khác).

| type | Trường | Dùng cho |
|---|---|---|
| `title` | `kicker`, `title`, `subtitle` (xuống dòng bằng `\n`), `image` | Slide mở đầu |
| `stats` | `stats: [{value, label, detail}]` (≤3), `panel: {heading, bullets}` | Phạm vi: số lớn bên trái, hộp danh sách bên phải |
| `cards` | `cards: [{name, detail, tag, highlight}]` (≤5), `note` | Vai trò, gói, lựa chọn |
| `palette` | `swatches: [{hex, name}]` (≤8), `boxes: [{heading, bullets}]` (≤2) | Design System |
| `screen` | `image`, `kicker`, `bullets` (3–5 câu ngắn) | Một màn hình: ảnh trái, ý chính phải |
| `numbered` | `image` (tùy chọn), `items: [{heading, detail}]` (≤4) | Thành phần, quy trình |
| `table` | `columns`, `colW` (tổng 9.0), `rows`, `note` | Dữ liệu mẫu (≤9 hàng) |
| `closing` | `items: [{heading, detail}]` (≤6) | Việc còn mở / bước tiếp theo |

Gạch đầu dòng là chuỗi thuần (không định dạng đậm bên trong) — một mục nhiều đoạn định dạng sẽ mất ký hiệu đầu dòng.

## Ví dụ rút gọn

```json
{
  "title": "Crimson Arena — Tài liệu yêu cầu",
  "footer": "Crimson Arena · Tài liệu yêu cầu",
  "backgrounds": "bg",
  "slides": [
    { "type": "title", "section": "Mở đầu", "kicker": "CRIMSON ARENA", "title": "Tài liệu yêu cầu", "subtitle": "Giai đoạn 1 · Khán giả\nPhiên bản 1.0 · 12/12/2026", "image": "shots/main.jpg" },
    { "type": "screen", "section": "Màn hình", "title": "Lịch thi đấu: lịch tháng có bộ lọc", "image": "shots/schedule.jpg", "kicker": "LỊCH THÁNG",
      "bullets": ["Quốc nội nhãn đỏ, Quốc tế nhãn trắng", "Lọc theo ngày/tháng/năm, đối thủ, giải", "Rê chuột vào trận mở Chi tiết trận"] },
    { "type": "closing", "section": "Tiếp theo", "title": "Việc còn mở", "items": [{ "heading": "Bản dịch", "detail": "Hoàn thiện EN/JA" }] }
  ]
}
```
