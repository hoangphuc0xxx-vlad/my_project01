# ITA203 — Lab 6: Tích hợp LLM API & Lưu lịch sử hội thoại

## 1. Chuẩn bị
Tạo database `ita203_lab6` trong PostgreSQL:
```sql
CREATE DATABASE ita203_lab6;
```
Copy `.env.example` thành `.env` trong thư mục `Lab6` và điền `OPENAI_API_KEY` thật của bạn (hoặc đặt `MOCK_LLM=true` nếu chỉ muốn test luồng lưu DB khi chưa có key).

## 2. Chạy ứng dụng (Windows, PowerShell)
```powershell
cd Lab6
..\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
fastapi dev main.py
```

## 3. Kiểm thử trên Swagger UI (http://127.0.0.1:8000/docs)
1. `POST /conversations` với `{"title": "Hỏi đáp Python"}` → lấy `id` (ví dụ `1`).
2. `POST /chat/1` với `{"message": "FastAPI là gì?"}` → tin nhắn user được lưu vào DB, toàn bộ lịch sử được gửi cho LLM, phản hồi của assistant được lưu lại vào DB và trả về.
3. `POST /chat/1` lần 2 với `{"message": "Nó khác Flask chỗ nào?"}` → chatbot nhớ ngữ cảnh từ câu trước.
4. `GET /conversations/1` → xem lại toàn bộ lịch sử hội thoại đã lưu trong PostgreSQL.
