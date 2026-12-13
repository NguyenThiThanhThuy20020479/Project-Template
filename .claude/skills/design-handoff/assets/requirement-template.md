# <Tên dự án> — Tài liệu yêu cầu tổng quan

Phiên bản 1.0 · <dd/mm/yyyy> · Trạng thái: <bản thiết kế mẫu / đã duyệt>

## 1. Giới thiệu

### 1.1 Mục đích tài liệu

Tài liệu này mô tả các yêu cầu **chung** của hệ thống: mục tiêu, phạm vi, người dùng, các quy định dùng chung cho mọi màn hình, yêu cầu phi chức năng và Design System. Yêu cầu chi tiết của từng màn hình nằm trong tài liệu Thiết kế cơ bản (Excel).

### 1.2 Bộ tài liệu dự án

| Tài liệu | Định dạng | Nội dung |
|---|---|---|
| Tài liệu yêu cầu tổng quan | Word | Tài liệu này — phần chung |
| Trình bày thiết kế | PPT | Design System và hình ảnh các màn hình |
| Thiết kế cơ bản | Excel | Danh sách chức năng, màn hình, item, xử lý sự kiện, message |
| Sơ đồ màn hình | Excel | Luồng chuyển giữa các màn hình, ảnh thu nhỏ từng màn hình |
| Định nghĩa API | Excel | Quy ước chung, từng API: tham số, dữ liệu gửi/nhận, mã lỗi |
| Thiết kế CSDL (ERD) | Excel | Sơ đồ quan hệ, danh sách bảng, khoá ngoại, định nghĩa cột và index |
| Danh sách message dùng chung | Excel | Mã, nội dung tiếng Việt/Anh, cách hiển thị |
| Thông số cấu hình môi trường | Excel | Biến môi trường theo từng môi trường |
| Hướng dẫn build hệ thống | Word | Build, cấu hình, triển khai |
| Thiết kế chi tiết | Excel | Module, hàm, xử lý chi tiết, định nghĩa CSDL |
| Unit test case | Excel | Trường hợp kiểm thử theo module |
| Báo cáo kết quả unit test | Excel | Kết quả chạy, tỉ lệ đạt, lỗi phát hiện |

### 1.3 Đối tượng đọc

- <Khách hàng / PO>: xác nhận phạm vi và yêu cầu chung.
- <Đội phát triển, kiểm thử>: nắm quy định chung trước khi đọc thiết kế cơ bản.

## 2. Tổng quan hệ thống

<2–3 câu: sản phẩm là gì, cho ai, giải quyết vấn đề gì.>

- **Mục tiêu**: <kết quả mong muốn, đo được nếu có>.
- **Bối cảnh**: <hiện trạng, lý do làm>.

## 3. Phạm vi

### 3.1 Trong phạm vi

- <N> màn hình dành cho **<vai trò>** (danh sách ở mục 5).
- <Thành phần dùng chung>.

### 3.2 Ngoài phạm vi

- <Chức năng / vai trò để giai đoạn sau>.

## 4. Người dùng và vai trò

| Vai trò | Mô tả | Giai đoạn |
|---|---|---|
| <Vai trò> | <Làm gì> | Hiện tại / Sau |

### 4.1 Phân quyền tổng quan

| Nhóm chức năng | <Vai trò 1> | <Vai trò 2> |
|---|---|---|
| <Nhóm> | Xem, sửa | Xem |

## 5. Danh sách chức năng tổng quan

Chi tiết từng chức năng (item, xử lý, message) xem tài liệu Thiết kế cơ bản; tiêu chí chấp nhận ở các file yêu cầu REQ của dự án.

| Mã | Chức năng | Màn hình | Ưu tiên |
|---|---|---|---|
| REQ-001 | <Tên chức năng> | SCR-001 | Bắt buộc |

## 6. Yêu cầu chung (áp dụng cho mọi màn hình)

### 6.1 Bố cục và điều hướng chung

- <Header, menu, footer, breadcrumb; màn hình sau đăng nhập.>

### 6.2 Ngôn ngữ

- <Danh sách ngôn ngữ, ngôn ngữ mặc định, vị trí nút chuyển.>

### 6.3 Định dạng dữ liệu

- **Ngày giờ**: <dd/mm/yyyy HH:mm, múi giờ>.
- **Số, tiền tệ**: <dấu phân cách, đơn vị>.

### 6.4 Nhập liệu và kiểm tra

- <Quy định chung: trường bắt buộc có dấu *, kiểm tra khi rời ô / khi bấm lưu, độ dài tối đa mặc định.>

### 6.5 Thông báo và xử lý lỗi chung

- <Vị trí, kiểu hiển thị lỗi/thành công/xác nhận; lỗi mạng, hết phiên, lỗi máy chủ.>

### 6.6 Tương tác

- <Quy ước popup, bàn phím, trạng thái đang tải, phân trang, sắp xếp.>

### 6.7 Hình ảnh do Quản trị đặt

- <Từng vị trí ảnh, kích thước, ảnh dự phòng khi trống.>

## 7. Yêu cầu phi chức năng

| Hạng mục | Yêu cầu |
|---|---|
| Bảo mật | <Xác thực, mật khẩu băm, HTTPS, phân quyền, khoá khi sai nhiều lần> |
| Hiệu năng | <Thời gian phản hồi, số người dùng đồng thời> |
| Khả dụng | <Thời gian hoạt động, bảo trì> |
| Trình duyệt, thiết bị | <Chrome, Edge, Safari bản mới nhất; độ rộng màn hình tối thiểu> |
| Nhật ký, giám sát | <Ghi log gì, không ghi dữ liệu nhạy cảm> |
| Sao lưu | <Tần suất, thời gian lưu> |

## 8. Design System

### 8.1 Phong cách

- <Từ khóa phong cách và cách thể hiện.>

### 8.2 Bảng màu

| Tên | Mã màu | Dùng cho |
|---|---|---|
| <Tên> | #RRGGBB | <Dùng ở đâu> |

### 8.3 Kiểu chữ

| Vai trò | Font |
|---|---|
| Tiêu đề, số liệu | <Font> |
| Nội dung | <Font> |

### 8.4 Thành phần dùng chung

- <Nút, ô nhập, bảng, thẻ, popup… — chi tiết trong Design System của dự án.>

## 9. Ràng buộc và giả định

- <Công nghệ bắt buộc, hạ tầng, tích hợp hệ thống khác.>
- Tên, con số, hình ảnh trong bản mẫu là dữ liệu giả lập.

## 10. Thuật ngữ

| Thuật ngữ | Giải thích |
|---|---|
| <Từ> | <Nghĩa> |

## 11. Việc còn mở

- **<Chủ đề>**: <điều chưa thống nhất>.
