# ITA203 — Lab 3: FastAPI, SQLAlchemy, PostgreSQL

## 1. Chuẩn bị
Cần cài và khởi động PostgreSQL. Dùng pgAdmin hoặc psql tạo một database tên `ita203_lab3`:
```sql
CREATE DATABASE ita203_lab3;
```
Trong `database.py`, mặc định URL kết nối:
`postgresql+psycopg2://postgres:postgres@localhost:5432/ita203_lab3`
Thay **mật khẩu** `postgres` bằng mật khẩu PostgreSQL thực tế của bạn. Bạn cũng có thể đặt biến môi trường `DATABASE_URL` thay vì sửa file.

## 2. Cài đặt và chạy (Windows, PowerShell)
```powershell
cd Lab3
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python seed.py
fastapi dev main.py
```
Mở http://127.0.0.1:8000/docs.

## 3. Test các API
- `GET /questions`: trả toàn bộ câu hỏi. Nếu chưa nạp dữ liệu, trả `[]`.
- `GET /questions/1`: trả câu hỏi có ID 1 (nếu tồn tại).
- `GET /questions/999`: trả HTTP 404 và JSON `{"detail":"Question not found"}` (nếu 999 không có trong DB).

## 4. Giải thích
- `database.py`: engine, SessionLocal, Base, DATABASE_URL.
- `models.py`: ORM model Question và bảng `questions`.
- `main.py`: tự tạo bảng bằng `Base.metadata.create_all(bind=engine)`; dependency `get_db()` dùng yield rồi đóng session; hai API GET và lỗi 404.
- `seed.py`: tiện ích **bổ sung** để có dữ liệu kiểm thử; không phải yêu cầu bắt buộc của đề.

## 5. Ghi chú
Lab 3 có mục tiêu giới thiệu Jinja2, nhưng **không có bài thực hành cụ thể yêu cầu template** trong phần cấu trúc lab; vì thế bài giải chỉ tập trung vào 3 bài được giao. Bài 4 do giáo viên bổ sung.
