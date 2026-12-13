# Quy ước dự án

## Mã ID
Định dạng (pattern) của mọi loại mã khai báo **một chỗ duy nhất**: `docs/id-scheme.yml`. Hook commit, CI, `scripts/trace.py`
và `scripts/office/build_xlsx.py` đều đọc file này; bảng dưới chỉ là bản dễ đọc. Xem nhanh: `python3 scripts/ids.py show`.

| Loại | Mẫu | Nơi lưu | Ví dụ |
|---|---|---|---|
| Yêu cầu | `REQ-NNN` | `docs/requirements/REQ-NNN-slug.md` | `REQ-012-dang-nhap-otp.md` |
| Màn hình | `SCR-NNN` | `design/pages/SCR-NNN-slug.*`, ảnh `design/screenshots/SCR-NNN-slug.png` | `SCR-005-login.html` |
| Quyết định | `ADR-NNN` | `docs/adr/ADR-NNN-slug.md` | `ADR-003-dung-redis-cho-otp.md` |
| Task | `TASK-NNN` hoặc số issue | `docs/plan.md` / GitHub Issues | `TASK-031` |
| API | `API-NNN` (trường `x-id`) | `api/openapi.yml` | `API-001` |
| Module | `MOD-<TÊN>` | `docs/specs/detail-design/<module>.yml` | `MOD-AUTH` |
| Hàm | `FN-<TÊN>-NNN` | trong file module | `FN-AUTH-001` |
| Unit test case | `UT-<TÊN>-NNN` | `docs/specs/unit-test/<module>.yml` | `UT-AUTH-001` |
| Message | `MSG-<E/W/I/C>NNN` (001–099 dùng chung, 101+ theo chức năng) | `docs/specs/messages.yml` | `MSG-E101` |
| Biến môi trường | `CHỮ_HOA_GẠCH_DƯỚI` | `docs/specs/config.yml` (sinh `.env.example`) | `DB_URL` |
| Lỗi | `BUG-NNN` | `docs/bugs/BUG-NNN-slug.md` | `BUG-007-otp-het-han-som.md` |

Mã không bao giờ dùng lại. Yêu cầu bị huỷ thì đổi trạng thái thành `deprecated`, không xoá file.

### Đổi mã định danh
**Đổi vài mã** (vd. `MSG-E101` → `MSG-E201`):
- Mã đã nằm trong bản gửi khách (`releases/`) hoặc đã có tag → **không đổi**: tạo mã mới, mã cũ để `deprecated` kèm ghi chú "thay bằng …".
- Chưa gửi ai → đổi bằng script, chạy thử trước rồi mới ghi:
  ```bash
  python3 scripts/rename_ids.py apply --map MSG-E101=MSG-E201              # chạy thử: in ra sẽ sửa gì
  python3 scripts/rename_ids.py apply --map MSG-E101=MSG-E201 --write      # ghi
  ```
  Script đổi mọi nơi (nguồn tài liệu, API, code, test, tên file kể cả dạng viết liền `test_REQ001_…`), đổi chéo được (A↔B),
  và dừng nếu mã mới đã tồn tại. Thêm dòng vào `history` của file nguồn. Commit: `docs(specs): đổi mã MSG-E101 → MSG-E201 [REQ-001]`.

**Đổi quy ước cho cả dự án** (vd. `REQ-NNN` → `FR-NNNN`):
1. Viết ADR: lý do, quy ước mới, đường dẫn bảng ánh xạ.
2. Lập bảng ánh xạ từ mọi mã đang có (trước khi sửa pattern), sửa tay nếu cần:
   `python3 scripts/rename_ids.py plan --kind REQ --to 'FR-{n:04d}' -o docs/id-renames/<ngày>-req.yml`
3. Sửa `pattern` và `example` trong `docs/id-scheme.yml`. Giai đoạn chuyển tiếp có thể nhận cả hai dạng: `'(?:REQ-\d{3,}|FR-\d{4})'`.
4. `python3 scripts/rename_ids.py apply docs/id-renames/<ngày>-req.yml` (chạy thử), rồi thêm `--write`.
5. Sửa tay các **ví dụ** trong hướng dẫn và công cụ (`rename.examples` trong `id-scheme.yml`: README, quy ước này, skill, agent…) cho khớp dạng mới.
6. `python3 scripts/trace.py --check` và `python3 scripts/office/build_xlsx.py all --check`, xuất lại tài liệu; commit chung một lần.

Không bao giờ sửa: `releases/`, lịch sử Git, ADR cũ, các phiên bản đã phát hành trong CHANGELOG. Bảng ánh xạ trong `docs/id-renames/` là cầu nối tra mã cũ ↔ mã mới.

## Trạng thái REQ
`draft` → `approved` → `in-progress` → `done` (hoặc `deprecated`).
REQ ở trạng thái `approved` trở lên **phải có ít nhất một test** — CI sẽ kiểm tra.

## Trạng thái BUG
`open` → `confirmed` (tái hiện được) → `fixing` → `fixed` (hoặc `wontfix` / `duplicate`).
BUG `fixed` **phải có test hồi quy** chứa mã BUG — CI sẽ kiểm tra. Mức `critical` sửa trên branch `hotfix/` từ tag đang chạy.

## Git
- Branch: `feat|fix|docs|refactor|chore/<REQ-NNN>-mo-ta`; sửa lỗi: `fix/BUG-NNN-mo-ta`; lỗi gấp trên production: `hotfix/BUG-NNN-mo-ta`.
- Commit (loại mã bắt buộc và các kiểu được miễn: mục `commit` của `docs/id-scheme.yml`): `<type>(<scope>): <mô tả> [REQ-NNN]`; sửa lỗi: `fix(<scope>): <mô tả> [BUG-NNN]` (thêm `[REQ-NNN]` nếu lỗi thuộc một REQ). Kiểu `chore|docs|ci|build|style` được phép không có REQ.
- Mỗi PR gắn ít nhất một REQ, dùng mẫu `.github/pull_request_template.md`.

## Version và tag
| Tag | Ý nghĩa | Khi nào |
|---|---|---|
| `design-vX.Y` | Bộ tài liệu thiết kế đã chốt (`docs/DESIGN-CHANGELOG.md`) | Khách hàng/PO duyệt thiết kế — skill design-handoff / design-update |
| `vX.Y.Z` | Bản phần mềm (SemVer, `CHANGELOG.md`) | Release — skill release-handover |

Bản chốt: thiết kế ở `releases/design-vX.Y_<yyyy-mm-dd>/`, phần mềm ở `releases/vX.Y.Z/`. Không sửa file trong `releases/` đã có.

## Truy vết nhanh
```bash
git log --grep="REQ-012" --oneline              # commit liên quan
git log --grep="BUG-007" --oneline              # commit sửa lỗi
git bisect start <bản-lỗi> <bản-tốt>            # tìm commit gây lỗi
git diff design-v1.0 design-v1.1 -- docs/       # tài liệu đổi gì
git blame <file>                                # dòng code từ commit nào
python3 scripts/trace.py                        # cập nhật ma trận truy vết
python3 scripts/trace.py --req BUG-007          # lỗi này: REQ, version, test, commit
```
