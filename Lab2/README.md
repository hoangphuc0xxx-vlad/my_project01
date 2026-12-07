# ITA203 — Lab 2: FastAPI

## 1. Chuẩn bị (Windows, PowerShell)
```powershell
cd Lab2
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev main.py
```
Nếu PowerShell không cho chạy Activate.ps1, mở Command Prompt và dùng `.venv\Scripts\activate.bat`.

## 2. Kiểm thử
Mở http://127.0.0.1:8000/docs (Swagger UI).

- `GET /` → `{"message":"Hello FastAPI"}`.
- `GET /students/1` → sinh viên có ID 1.
- `GET /students?page=1&limit=2` → hai sinh viên đầu.
- `GET /students?page=2&limit=2` → sinh viên tiếp theo.
- `POST /students` → chọn **Try it out** rồi gửi body:
```json
{"name":"Pham Ha","age":20}
```
Sau đó `GET /students` để kiểm tra sinh viên mới.

## 3. Ghi chú
- `student_id` nằm trong **Path parameter**.
- `page` và `limit` nằm trong **Query parameter**; mặc định 1 và 10.
- `Student(BaseModel)` kiểm tra `name` là chuỗi, `age` là số nguyên.
- Danh sách lưu trong RAM, sẽ mất dữ liệu thêm mới khi restart.
- Bài 4: giáo viên bổ sung, đề chưa có nội dung.
