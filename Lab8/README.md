# ITA203 — Lab 8: Biến môi trường (.env), Bảo mật API Key & Logging

## 1. Quản lý biến môi trường (Bài 1)
- File `.env` đặt ở thư mục gốc `ita203/.env` (tham khảo mẫu `.env.example`).
- File `.gitignore` ở thư mục gốc đã bỏ qua `.env` và `*.log` để tránh lộ bí mật lên GitHub.
- `Lab8/main.py` dùng `python-dotenv` (`load_dotenv()`) nạp `OPENAI_API_KEY`, `DB_PASSWORD`, `API_SECRET_KEY`.

## 2. Chạy ứng dụng (Windows, PowerShell)
```powershell
cd Lab8
..\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
fastapi dev main.py
```

## 3. Kiểm thử Bảo mật & Logging (Bài 2 & 3)
- `GET /health`: Công khai, không cần API Key.
- `POST /predict` và `POST /chat`: Yêu cầu header `X-API-Key` khớp với `API_SECRET_KEY` trong `.env` (mặc định `ita203-secret-key-2026`).
  - Gửi thiếu hoặc sai key → trả HTTP **403 Forbidden** (`{"detail": "Could not validate API Key"}`).
  - Gửi đúng key → trả HTTP **200 OK**.
- Trên Swagger UI (http://127.0.0.1:8000/docs), bấm nút **Authorize** ở góc phải trên và nhập `ita203-secret-key-2026` để test các endpoint có khóa.
- Log được ghi đồng thời ra console và file `Lab8/app.log` với các mức `INFO` và `ERROR`.
