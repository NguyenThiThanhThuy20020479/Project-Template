# Dựng màn hình mẫu — bài học thực tế

## Bố cục và thị giác

- **Khu đầu trang vừa màn hình:** canvas không có viewport thật, nên chiều cao màn hình là một tham số chỉnh được (vd. `screenH`, mặc định 900) và khu đầu trang `min-height: screenH - chiều cao thanh điều hướng`. Ghi chú trong tài liệu rằng bản thật dùng `100vh`/`100dvh`.
- **Ảnh nền chìm** chỉ đặt trong khu đầu trang nếu người dùng muốn; phủ cả trang thường làm rối.
- **Nội dung chính căn giữa** trong khu đầu trang (vd. trận tiếp theo: hai đội, giờ, đếm ngược, nút).
- **Thẻ nổi bật kiểu "trading card":** nền gradient, chữ số lớn dạng viền (`color: transparent; -webkit-text-stroke`) đặt *sau* ảnh tách nền. Đừng dùng `mix-blend-mode` cho ảnh người: nó nhuộm màu khuôn mặt. Nếu ảnh có nền, tách nền thành PNG trong suốt.
- **Màu chữ trên nền đối lập:** nhãn trắng trên nền tối, nhãn gradient đỏ… Kiểm tra mọi nhãn còn đọc được sau khi đổi theme.

## Popup khi rê chuột

- Mở bằng `onMouseEnter` + `onFocus`, đóng bằng `onMouseLeave` + `onBlur`; phần tử kích hoạt cần `tabindex="0"` và `aria-label`.
- Popup đặt `pointer-events: none` để không nháy khi chuột đi qua.
- **Không che phần tử đang rê:** chọn phía mở theo vị trí (cột thứ 2–5 của lịch mở sang phải, thứ 6–CN mở sang trái; cầu thủ nửa phải sân mở sang trái).
- Popup nằm trong khung `overflow: auto` sẽ bị cắt: đặt popup ra ngoài khung cuộn, trong một wrapper `position: relative`.
- Trên canvas, vị trí tính bằng hằng số đo ở độ rộng 1280px (chiều cao hàng, đầu bảng…). Đo bằng render tĩnh + script trong trình duyệt, rồi ghi rõ trong tài liệu rằng bản thật phải đo DOM.
- Một popup dùng chung cho nhiều nguồn (danh sách + sơ đồ) giúp ảnh của mỗi đối tượng chỉ cần thả một lần.

## Khung ảnh do quản trị thay

- Trên canvas kiểu `.dc.html`, `data-picture-slot` **không được nằm trong `<sc-for>` hay component import**. Với danh sách cần ảnh riêng từng phần tử: một popup ngoài vòng lặp, bên trong là N khối `<sc-if>` tĩnh, mỗi khối một khung ảnh.
- Báo người dùng khung ảnh nào là riêng (phải thả ảnh lại) và cách làm hiện khung (vd. rê chuột cho popup hiện ra).

## Quy tắc canvas `.dc.html` (nếu dùng)

- `{{lỗ}}` chỉ là đường dẫn có dấu chấm, không phải biểu thức: tính trước trong `renderVals()`.
- Trang dùng `expand: "fill"`; `$preview` đặt kích thước khung xem; cập nhật cả chiều cao khung trong `canvas.json` khi trang cao lên.
- Sửa nhỏ một file: công cụ sửa theo đoạn; nhiều file: đăng cả file với `base_version` là bản đang chạy. Gặp xung đột thì đọc lại rồi làm lại.

## Xác minh trước khi báo xong

1. **Chạy logic:** trích class component, chạy trong Node với `DCLogic` giả (`setState` = `Object.assign`), gọi `renderVals()` ở các trạng thái cần thử (popup mở, bộ lọc bật).
2. **Render tĩnh:** điền `sc-for`/`sc-if`/`{{lỗ}}` từ kết quả, nhúng CSS Design System, lưu HTML trong thư mục phiên (trình duyệt của app không mở được thư mục scratchpad).
3. **Chụp và nhìn** ở 1280px: popup đúng chỗ? chữ đọc được? không tràn?
4. Xóa file render tạm sau khi xong.
5. Báo người dùng: đã kiểm gì, chưa kiểm gì.

## Rà soát nhất quán trước khi viết tài liệu

Chạy qua danh sách này; mỗi lỗi tìm thấy là một câu hỏi cho người dùng hoặc một dòng "Việc còn mở":

- Link điều hướng tới màn hình đã bỏ (vd. "Quản trị" sau khi bỏ màn hình quản trị) — kiểm tra **mọi** trang, kể cả trang ít sửa.
- Cùng một đối tượng có trạng thái khác nhau giữa các trang (trận "trực tiếp" ở trang chủ nhưng "kết thúc" trên lịch).
- Thứ ngày khớp với ngày (dùng `new Date()` kiểm tra).
- Tổng/điểm/thống kê khớp với chi tiết (vd. tổng thắng–hòa–thua khớp danh sách đối đầu).
- Câu mô tả tự do (ghi chú, "trận tới…") khớp với dữ liệu có cấu trúc.
- Ngôn ngữ: trang nào đã có bản dịch, trang nào mới có nút chuyển.
