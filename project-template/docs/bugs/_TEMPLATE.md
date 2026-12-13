---
id: BUG-NNN
title: <Mô tả ngắn hiện tượng>
status: open             # open | confirmed | fixing | fixed | wontfix | duplicate
severity: major          # critical | major | minor | trivial
req: []                  # REQ bị ảnh hưởng, vd: [REQ-012]
found_in: <version/commit/môi trường, vd: v1.0.0 staging>
fixed_in: <version, điền khi sửa xong>
reported_by: <ai báo, ngày>
---

# BUG-NNN: <Mô tả ngắn>

## Hiện tượng
<Người dùng thấy gì.>

## Các bước tái hiện
1. ...
2. ...

**Kết quả mong đợi:** ...
**Kết quả thực tế:** ...
**Log / ảnh chụp:** ...

## Nguyên nhân gốc (điền khi đã tìm ra)
<Vì sao xảy ra — file:dòng, commit gây lỗi (`git bisect` nếu có).>

## Cách sửa
<Sửa gì, vì sao sửa ở đó, có ảnh hưởng chỗ khác không.>

## Test hồi quy
<Tên test tái hiện lỗi — đỏ trước khi sửa, xanh sau khi sửa. Tên chứa mã BUG, vd test_BUG007_...>

## Lịch sử
| Ngày | Thay đổi | Người |
|---|---|---|
| YYYY-MM-DD | Báo lỗi | |
