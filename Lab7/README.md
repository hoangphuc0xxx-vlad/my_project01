# ITA203 — Lab 7: BackgroundTasks & Quản lý trạng thái Job

## 1. Chuẩn bị
Tạo database `ita203_lab7` trong PostgreSQL:
```sql
CREATE DATABASE ita203_lab7;
```
Mặc định `database.py` dùng:
`postgresql+psycopg2://postgres:0807204@localhost:5432/ita203_lab7`

## 2. Chạy ứng dụng (Windows, PowerShell)
```powershell
cd Lab7
..\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev main.py
```

## 3. Giải thích Bài 1: Vì sao xử lý đồng bộ `time.sleep(10)` không tốt cho người dùng?
- **Trải nghiệm người dùng kém (UX)**: Trình duyệt/client bị treo chờ 10 giây, không có phản hồi tức thì, người dùng tưởng ứng dụng bị lỗi và bấm gửi lại nhiều lần.
- **Nguy cơ Timeout**: Nhiều reverse proxy / load balancer (Nginx, Cloudflare, API Gateway) có timeout ngắn; tác vụ AI lâu sẽ bị ngắt kết nối (504 Gateway Timeout).
- **Nghẽn tài nguyên server**: Giữ kết nối HTTP mở suốt thời gian xử lý làm chiếm worker/thread của server, giảm khả năng phục vụ các request khác.

## 4. Kiểm thử trên Swagger UI (http://127.0.0.1:8000/docs)
1. **Bài 1 (Blocking)**: Gọi `POST /summarize` với `{"text": "FastAPI is a modern web framework for building APIs with Python."}` → quan sát tab Network sẽ thấy request pending đủ ~10s mới trả response.
2. **Bài 2 & 3 (Async + Polling)**:
   - Gọi `POST /summarize_async` với cùng payload → nhận ngay `{"job_id": 1, "status": "pending"}` trong vài mili-giây.
   - Gọi `GET /jobs/1` ngay sau đó → `status` là `"pending"`, `result_text` là `null`.
   - Đợi ~10 giây rồi gọi lại `GET /jobs/1` → `status` chuyển thành `"done"` và có `result_text`.
