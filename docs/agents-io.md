# Đầu vào / đầu ra của các agent

Mỗi lần phiên chính gọi một agent là một "hợp đồng": phiên chính truyền **đầu vào** đủ trường bắt buộc,
agent trả về **báo cáo** đúng khuôn. Nhờ khuôn cố định, phiên chính (và bạn) đọc kết quả nhanh,
biết bước tiếp theo, và dán được báo cáo vào PR để truy vết.

Chi tiết từng agent nằm trong `.claude/agents/<tên>.md` (mục "Đầu vào" và "Đầu ra").

## 1. Cách gọi một agent

Phiên chính gọi agent bằng một lời nhắn có các trường đầu vào, ví dụ:

```text
Dùng agent test-writer.
req: REQ-012
ac: AC1, AC2, AC3
task: TASK-031
```

Bạn cũng có thể nói thẳng với Claude: "dùng test-writer viết test cho REQ-012" — phiên chính tự điền các trường.

## 2. Khuôn báo cáo chung (mọi agent)

```markdown
## Báo cáo <tên-agent>
- **Mã xử lý:** <REQ-NNN / BUG-NNN / TASK-NNN / version>
- **Kết quả:** XONG | CẦN NGƯỜI DÙNG | DỪNG          (reviewer: ĐẠT | KHÔNG ĐẠT)
- **File đã tạo/sửa:**
  - <đường dẫn> — <làm gì>
- **Cần người dùng quyết định:** <danh sách đánh số — hoặc "không">
- **Bước tiếp theo đề xuất:** <agent/skill tiếp theo + đầu vào của nó>

### Chi tiết
<bảng riêng của từng agent>
```

| Kết quả | Nghĩa | Phiên chính làm gì |
|---|---|---|
| `XONG` | Làm hết việc, đạt điều kiện xong | Chuyển sang "Bước tiếp theo đề xuất" |
| `CẦN NGƯỜI DÙNG` | Làm được một phần, cần bạn chọn/trả lời | Hỏi bạn đúng các câu trong "Cần người dùng quyết định", rồi gọi lại agent |
| `DỪNG` | Không thể làm tiếp (thiếu thông tin, sai tiền điều kiện) | Báo bạn lý do; không tự đoán thay agent |

## 3. Bảng tổng hợp

| Agent | Đầu vào bắt buộc | Đầu vào tuỳ chọn | Được ghi vào | Đầu ra chính (phần "Chi tiết") | Dừng khi |
|---|---|---|---|---|---|
| `requirement-analyst` | `nguon`, `loai` (moi/thay-doi) | `req_lien_quan`, `tra_loi` | `docs/requirements/` | Bảng REQ: tên, trạng thái, số AC, câu hỏi mở, có giao diện? | Quá mơ hồ, mâu thuẫn REQ đã duyệt |
| `architect` | `req` (đã approved) | `cau_hoi`, `rang_buoc` | `docs/adr/`, `api/`, REQ (adrs, apis), `docs/specs/db.yml`, `docs/specs/detail-design/` | Bảng ADR: vấn đề, phương án chọn/loại, lý do; API đổi; rủi ro | REQ chưa duyệt |
| `test-writer` | `req` | `ac`, `task`, `loai_test` | `tests/`, `docs/specs/unit-test/` | Bảng test ↔ AC ↔ kết quả chạy; AC chưa test được | AC mơ hồ, không chạy được test |
| `bug-fixer` | `bug` | `ban_tot`, `ban_loi`, `log` | `src/`, `tests/`, `docs/specs/unit-test/` (case hồi quy), file BUG, CHANGELOG | Nguyên nhân gốc; test đỏ→xanh; commit; chỗ nghi lỗi tương tự | Không tái hiện được, cần đổi kiến trúc |
| `reviewer` | `pham_vi`, `ma` | `trong_tam` | (không ghi gì) | Checklist ĐẠT/KHÔNG ĐẠT; bảng phát hiện CHẶN/NÊN SỬA/GÓP Ý | — |
| `doc-writer` | `muc_dich` (task-xong/release) | `tu_tag`, `version`, `tai_lieu` | `CHANGELOG.md`, `docs/handover/`, file Office trong `releases/vX.Y.Z/` | Bảng mã ↔ dòng CHANGELOG; chỗ chưa kiểm chứng | — |

## 4. Agent nối nhau thế nào

Đầu ra "Bước tiếp theo đề xuất" của agent trước chính là đầu vào của agent sau:

| Từ | Đầu ra dùng làm đầu vào | Tới |
|---|---|---|
| requirement-analyst | REQ đã `approved` → `req` | architect, test-writer |
| architect | ADR accepted + API → bối cảnh | skill task-breakdown |
| task-breakdown | TASK-NNN trong `docs/plan.md` | skill implement-task: test-writer → code → reviewer → doc-writer |
| test-writer | Test đỏ → mục tiêu | phiên chính code |
| phiên chính code / bug-fixer | branch + commit → `pham_vi`, `ma` | reviewer |
| reviewer | ĐẠT → | doc-writer (`task-xong`) → mở PR |
| reviewer | KHÔNG ĐẠT → danh sách CHẶN | phiên chính / bug-fixer sửa → reviewer lại |
| skill release-handover | `tu_tag`, `version` | doc-writer (`release`) |

## 5. Lưu báo cáo để truy vết

- Báo cáo `reviewer` và `bug-fixer`: dán phần đầu (5 dòng) vào mô tả PR.
- Báo cáo `architect`: nội dung đã nằm trong ADR — không cần lưu thêm.
- Báo cáo `requirement-analyst`: câu hỏi và câu trả lời nằm trong bảng "Lịch sử" của REQ.
- Không dựa vào lịch sử trò chuyện để truy vết — nó mất khi xoá phiên.
