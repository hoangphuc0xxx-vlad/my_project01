# ITA203 — Lab 4: Model vs Schema & CRUD API với PostgreSQL

## 1. Chuẩn bị
Tạo database `ita203_lab4` trong PostgreSQL (nếu chưa có):
```sql
CREATE DATABASE ita203_lab4;
```
Mặc định `database.py` dùng:
`postgresql+psycopg2://postgres:0807204@localhost:5432/ita203_lab4`
Có thể ghi đè bằng biến môi trường `DATABASE_URL`.

## 2. Chạy ứng dụng (Windows, PowerShell)
```powershell
cd Lab4
..\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev main.py
```
Mở Swagger UI tại: http://127.0.0.1:8000/docs

## 3. Giải thích Bài 1: Tại sao không nên dùng chung 1 class cho ORM Model và Pydantic Schema?
- **Khác mục đích sử dụng**: ORM Model (`models.py`) ánh xạ trực tiếp tới bảng và cột trong PostgreSQL; Pydantic Schema (`schemas.py`) chịu trách nhiệm validate dữ liệu JSON từ client và format dữ liệu trả về.
- **Bảo mật & tránh lộ thông tin**: Schema tạo mới (`ProductCreate`) không chứa các trường tự sinh hoặc nhạy cảm (`id`, `password_hash`, `created_at`...), giúp ngăn client truyền đè giá trị không mong muốn (mass assignment) và không làm lộ cột nội bộ ra ngoài.
- **Tách biệt tầng dữ liệu**: Có thể thay đổi cấu trúc bảng DB hoặc thêm trường tính toán ở API mà không phá vỡ lẫn nhau.

## 4. Các endpoint đã triển khai
- `POST /products`: Tạo sản phẩm mới (`ProductCreate`), lưu vào PostgreSQL.
- `GET /products`: Lấy toàn bộ danh sách sản phẩm.
- `GET /products/{product_id}`: Lấy chi tiết một sản phẩm (404 nếu không tồn tại).
- `PUT /products/{product_id}`: Cập nhật toàn bộ thông tin sản phẩm theo ID (404 nếu không tồn tại).
- `DELETE /products/{product_id}`: Xóa sản phẩm theo ID (404 nếu không tồn tại).
