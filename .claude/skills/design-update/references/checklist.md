# Checklist khi cập nhật

## Rà soát nhất quán

Chạy qua danh sách này; mỗi lỗi tìm thấy là một câu hỏi cho người dùng hoặc một dòng "Việc còn mở":

- Link điều hướng tới màn hình đã bỏ (vd. "Quản trị" sau khi bỏ màn hình quản trị) — kiểm tra **mọi** trang, kể cả trang ít sửa.
- Cùng một đối tượng có trạng thái khác nhau giữa các trang (trận "trực tiếp" ở trang chủ nhưng "kết thúc" trên lịch).
- Thứ ngày khớp với ngày (dùng `new Date()` kiểm tra).
- Tổng/điểm/thống kê khớp với chi tiết (vd. tổng thắng–hòa–thua khớp danh sách đối đầu).
- Câu mô tả tự do (ghi chú, "trận tới…") khớp với dữ liệu có cấu trúc.
- Ngôn ngữ: trang nào đã có bản dịch, trang nào mới có nút chuyển.

## Trích lại dữ liệu mẫu
Bản mẫu thường viết cứng dữ liệu trong từng màn hình (`renderVals()` hoặc script). Khi bàn giao, tách ra JSON để code thật đọc một chỗ và sau này thay bằng API.



1. **Liệt kê thực thể** xuất hiện trên các màn hình: vd. bóng đá → đội, sân, trận, cầu thủ, bảng xếp hạng; bán hàng → sản phẩm, danh mục, đơn hàng, khách.
2. **Chọn khóa** cho mỗi thực thể: mã ngắn có sẵn (mã đội `CA`, số áo) hoặc slug không dấu từ tên (`san-ha-thanh`).
3. **Trích bằng script, không chép tay.** Lấy chuỗi literal của hằng số (`const X = [...]`) bằng cách đếm ngoặc, `eval` trong Node, rồi biến đổi:

```js
const grab = (src, name) => {
  const start = src.indexOf(`const ${name} = `) + `const ${name} = `.length;
  let depth = 0, k = start;
  for (; k < src.length; k++) {
    const ch = src[k];
    if ('[{('.includes(ch)) depth++;
    else if (']})'.includes(ch)) { if (--depth === 0) { k++; break; } }
    else if (ch === "'") { k++; while (src[k] !== "'") { if (src[k] === '\\') k++; k++; } }
  }
  return eval('(' + src.slice(start, k) + ')');
};
```

4. **Chuẩn hóa:**
   - Mảng vị trí (`[no, name, pos, a, b]`) → đối tượng có tên trường rõ nghĩa (`number`, `name`, `position`…).
   - Chuỗi gộp (`'Hà Nội · 22.000 chỗ · cỏ tự nhiên'`) → trường riêng (`city`, `capacity: 22000`, `surface`).
   - Ngày theo ISO (`2026-12-03`); trạng thái là mã (`finished` / `scheduled`), nhãn hiển thị để cho i18n.
   - Giá trị chưa có (trận chưa đá) là `null`, không phải chuỗi rỗng.
   - Trường ảnh để `null` kèm ghi chú "chờ quản trị tải lên".
5. **Tham chiếu bằng khóa:** trận ghi `home: "CA"`, `venue: "san-ha-thanh"` thay vì lặp lại tên.
6. **Kiểm tra:**
   - Mọi file JSON đọc được.
   - Mọi khóa tham chiếu tồn tại.
   - Số suy ra khớp (điểm = 3×thắng + hòa; tổng thắng/hòa/thua khớp danh sách).
   - Ghi mọi mâu thuẫn giữa các màn hình vào `CLAUDE.md`, mục "Mâu thuẫn dữ liệu đã biết".
7. **Viết `data/README.md`:** bảng file → nội dung, rồi mỗi file một mục giải thích trường không hiển nhiên (mã trạng thái, đơn vị, góc nhìn của kết quả w/d/l, hệ tọa độ phần trăm…).
