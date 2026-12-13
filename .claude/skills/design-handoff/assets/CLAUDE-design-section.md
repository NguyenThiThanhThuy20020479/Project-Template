## Thiết kế

> Mục này do skill `design-handoff` / `design-update` chèn và cập nhật. Phần còn lại của CLAUDE.md giữ nguyên.

### Nguồn sự thật giao diện — đọc trước khi code màn hình
| Cần biết | Xem ở đâu |
|---|---|
| Hành vi, phạm vi tổng thể | `docs/requirement.md` (tổng hợp) và `docs/requirements/REQ-*.md` (chi tiết, AC) |
| Giao diện từng màn hình | `design/pages/SCR-NNN-*` |
| Màu, font, khoảng cách, bo góc, bóng | `design/system/tokens.css` (và `tokens.json` nếu có) |
| Class thành phần giao diện | `design/system/components/` |
| Trông như thế nào khi xong | `design/screenshots/SCR-NNN-*.png` |
| Dữ liệu mẫu | `data/*.json` (xem `data/README.md`) |

Khi REQ, `requirement.md` và thiết kế khác nhau: hỏi người dùng, không tự chọn.
**Không đọc `releases/` để code** — đó là bản chốt của các version cũ. **Không đọc `xem-thu/`** — bản xem thử có ảnh thật.

### Cách đọc file thiết kế
<Nếu là `.dc.html` từ canvas, giữ nguyên đoạn dưới; nếu là HTML thường, mô tả ngắn cấu trúc.>

Đây là bản mẫu, **không phải code để copy nguyên**. Dùng làm đặc tả giao diện:
- `<helmet>`: font và CSS riêng của trang — phần theme phủ lên Design System là giao diện đích, phải giữ.
- `{{tên}}`: giá trị lấy từ `renderVals()` trong `<script>` cuối file.
- `<sc-for list="{{x}}" as="y">`: lặp. `<sc-if value="{{x}}">`: hiện khi đúng.
- `<dc-import name="X">`: nhúng thành phần `X.dc.html`.
- `data-picture-slot`: vị trí ảnh do quản trị thay — trong code thật là ảnh từ dữ liệu, có ảnh dự phòng khi trống.
- `this.state` / `setState`: logic tương tác — viết lại theo framework đã chọn.
- `$preview` và các tham số chỉ để xem trên canvas (vd. `screenH`): bỏ khi code thật.
- Dữ liệu viết cứng đã được tách ra `data/*.json`; đọc từ đó.

### Quy ước giao diện
- **Giao diện:** bám sát `design/pages` và ảnh chụp; màu và font lấy từ token, không thêm mã màu mới.
- **Ngôn ngữ:** mọi chữ hiển thị đi qua i18n, đủ <danh sách ngôn ngữ> (mặc định <ngôn ngữ>).
- **Popup / tương tác:** mở được bằng chuột và bàn phím; vị trí tính theo kích thước thật của phần tử, không dùng hằng số đo trên canvas.
- **Ảnh:** không đưa ảnh người thật, logo hay địa điểm có thật vào dự án.
- **Phạm vi:** chỉ làm phần cho <vai trò>; không dựng màn hình giai đoạn sau trừ khi người dùng yêu cầu.

### Thứ tự làm đề xuất (dùng khi task-breakdown lập kế hoạch)
1. Nền: token + CSS thành phần + theme, font, điều hướng, chuyển ngôn ngữ.
2. Lớp dữ liệu đọc `data/*.json` (sau thay bằng API không phải sửa component).
3. Thành phần dùng chung.
4. <Các màn hình theo thứ tự SCR.>

### Kiểm tra mỗi màn hình
Chạy dev server, mở trang ở <độ rộng> và so với `design/screenshots/`: bố cục, màu, chữ, trạng thái popup. Thử bộ lọc, chuyển ngôn ngữ, phím Tab.

### Mâu thuẫn dữ liệu đã biết (hỏi người dùng trước khi sửa)
- <Liệt kê, hoặc "Chưa có".>
