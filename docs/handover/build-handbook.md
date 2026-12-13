# <Tên dự án> — Hướng dẫn build hệ thống

Phiên bản 1.0 · <dd/mm/yyyy> · Áp dụng cho phần mềm <vX.Y.Z>

## 1. Giới thiệu

### 1.1 Mục đích

Tài liệu hướng dẫn lấy mã nguồn, cấu hình, build, kiểm thử, đóng gói và triển khai hệ thống lên từng môi trường. Người đọc làm theo từ đầu đến cuối là dựng được hệ thống mà không cần hỏi đội phát triển.

### 1.2 Đối tượng đọc

- Lập trình viên mới vào dự án: mục 3 đến 6.
- Người vận hành, DevOps: mục 7 đến 11.

### 1.3 Tài liệu liên quan

| Tài liệu | Nội dung |
|---|---|
| Thông số cấu hình môi trường (Excel) | Toàn bộ biến môi trường, giá trị theo từng môi trường, nơi lưu bí mật |
| Danh sách message dùng chung (Excel) | Mã và nội dung thông báo, mã lỗi API |
| Thiết kế chi tiết (Excel) | Module, hàm, định nghĩa CSDL |
| `CHANGELOG.md` | Thay đổi của từng phiên bản |

## 2. Tổng quan

### 2.1 Thành phần hệ thống

| Thành phần | Công nghệ | Thư mục | Sản phẩm build |
|---|---|---|---|
| Backend API | <Java 21, Spring Boot 3> | `src/` | `<app>.jar`, Docker image `<registry>/<app>-api` |
| Frontend | <React, Vite> | `<web/>` | Thư mục tĩnh `dist/`, Docker image `<registry>/<app>-web` |
| Cơ sở dữ liệu | <PostgreSQL 16> | `<db/migration/>` | Script migration <Flyway> |

### 2.2 Luồng build

1. Lấy mã nguồn từ Git theo tag phiên bản.
2. Build và chạy unit test.
3. Đóng gói Docker image, gắn tag trùng phiên bản.
4. Triển khai lên môi trường, chạy migration CSDL.
5. Kiểm tra sau triển khai.

## 3. Yêu cầu môi trường

| Công cụ | Phiên bản | Kiểm tra |
|---|---|---|
| Git | ≥ 2.30 | `git --version` |
| <JDK> | <21> | `java -version` |
| <Node.js> | <20 LTS> | `node -v` |
| Docker, Docker Compose | ≥ 24 | `docker compose version` |
| Python 3 | ≥ 3.9 | `python3 --version` (hook commit, script truy vết, xuất tài liệu) |

Máy build cần tối thiểu <4> CPU, <8> GB RAM, <20> GB trống. Truy cập được <registry> và <kho thư viện Maven/npm>.

## 4. Lấy mã nguồn

```bash
git clone <URL repository>
cd <thư mục>
git config core.hooksPath .githooks
```

Build một phiên bản đã phát hành: `git checkout v<X.Y.Z>`. Không build phiên bản giao khách từ một nhánh đang phát triển.

## 5. Cấu hình

1. Tạo file cấu hình máy cá nhân từ mẫu:

```bash
cp .env.example .env
```

2. Điền các biến đánh dấu "bắt buộc, bí mật" (mật khẩu DB, khoá ký token). Danh sách đầy đủ, ý nghĩa và giá trị từng môi trường: tài liệu Thông số cấu hình môi trường.
3. Không commit file `.env`. Bí mật của dev, staging, production lấy từ <Vault / GitHub Actions secrets>, không gửi qua chat hay email.

> Thêm hoặc đổi một biến môi trường: sửa `docs/specs/config.yml`, chạy lại lệnh sinh `.env.example` và cập nhật tài liệu Excel trong cùng một commit.

## 6. Build và chạy trên máy

### 6.1 Khởi động cơ sở dữ liệu

```bash
docker compose up -d db
```

### 6.2 Build và chạy test

```bash
<./mvnw clean package>
<./mvnw test>
```

Kết quả test (JUnit XML) nằm ở `<target/surefire-reports/>`, dùng để xuất Báo cáo kết quả unit test.

### 6.3 Chạy ứng dụng

```bash
<./mvnw spring-boot:run>
```

Mở `http://localhost:<8080>`. Kiểm tra nhanh: `curl http://localhost:<8080>/actuator/health` trả về `UP`.

### 6.4 Chạy toàn bộ bằng Docker Compose

```bash
docker compose up --build
```

## 7. Đóng gói Docker image

```bash
docker build -t <registry>/<app>-api:<X.Y.Z> .
docker push <registry>/<app>-api:<X.Y.Z>
```

Tag image trùng tag Git `v<X.Y.Z>`. Không dùng tag `latest` cho staging và production.

## 8. CI/CD

| Bước | Khi nào chạy | Việc làm | Dừng khi |
|---|---|---|---|
| Kiểm tra | Mỗi pull request | Build, unit test, kiểm tra truy vết và nguồn tài liệu | Test đỏ, thiếu mã REQ/BUG |
| Build image | Merge vào `main` | Build, đẩy image tag `<commit>` | Build lỗi |
| Deploy dev | Sau build image | Triển khai tự động lên dev | Kiểm tra sau triển khai lỗi |
| Deploy staging | Tạo tag `vX.Y.Z` | Triển khai image của tag | Kiểm tra sau triển khai lỗi |
| Deploy production | Người phê duyệt bấm duyệt | Triển khai image đã chạy trên staging | Không có phê duyệt |

File pipeline: `.github/workflows/`.

## 9. Triển khai từng môi trường

| Môi trường | URL | Cách triển khai | Người phê duyệt |
|---|---|---|---|
| dev | <https://dev.tên-miền> | Tự động khi merge `main` | — |
| staging | <https://staging.tên-miền> | Tự động khi có tag | <Trưởng nhóm> |
| production | <https://tên-miền> | Thủ công qua pipeline | <PO / khách hàng> |

### 9.1 Migration cơ sở dữ liệu

- Migration chạy tự động khi ứng dụng khởi động (<Flyway>). Script nằm ở `<db/migration/>`, đặt tên `V<số>__<mô tả>.sql`, không sửa script đã chạy.
- Trước khi triển khai production: sao lưu CSDL.

### 9.2 Quay lại phiên bản trước (rollback)

1. Triển khai lại image của phiên bản trước: `<registry>/<app>-api:<X.Y.Z-1>`.
2. Nếu phiên bản mới có migration không tương thích ngược: khôi phục CSDL từ bản sao lưu ở mục 9.1.
3. Ghi lại sự cố thành file BUG.

## 10. Phát hành và bàn giao

1. Chốt `CHANGELOG.md`, tạo tag `vX.Y.Z` (skill `release-handover`).
2. Xuất bộ tài liệu vào `releases/vX.Y.Z/`: thiết kế chi tiết, unit test case, báo cáo unit test, thông số cấu hình môi trường, danh sách message, tài liệu này.
3. Gửi khách hàng: thư mục `releases/vX.Y.Z/` và tag image.

## 11. Kiểm tra sau triển khai

| Kiểm tra | Cách làm | Kết quả đúng |
|---|---|---|
| Ứng dụng sống | `GET /actuator/health` | `UP` |
| Kết nối CSDL | Xem log khởi động | Không có lỗi kết nối, migration thành công |
| Đăng nhập | Đăng nhập bằng tài khoản kiểm thử | Vào được trang chủ |
| Phiên bản | `GET /actuator/info` | Trùng `X.Y.Z` vừa triển khai |

## 12. Lỗi thường gặp

| Hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Ứng dụng không khởi động, báo thiếu biến | Chưa có biến bắt buộc trong `.env` | So với `.env.example`, điền đủ |
| Không kết nối được CSDL | DB chưa chạy hoặc sai `DB_URL` | `docker compose ps`, kiểm tra `DB_URL` |
| Commit bị từ chối | Thiếu mã REQ/BUG trong message | Viết lại theo `docs/conventions.md` |
| Test chạy được ở máy, đỏ trên CI | Khác múi giờ, khác dữ liệu | Cố định múi giờ, dữ liệu test |

## 13. Lịch sử sửa đổi

| Phiên bản | Ngày | Người sửa | Nội dung |
|---|---|---|---|
| 1.0 | <dd/mm/yyyy> | <Người lập> | Tạo mới |
