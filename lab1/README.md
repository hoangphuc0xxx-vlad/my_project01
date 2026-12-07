# Lab 1 + 2 + 3: Quản lý sản phẩm

Tích hợp HTML của Lab1, FastAPI của Lab2 và SQLAlchemy của Lab3 trong lab1.

Chạy từ thư mục gốc ita203:

```powershell
python -m pip install -r lab1/requirements.txt
python -m uvicorn lab1.main:app --reload
```

Mở http://127.0.0.1:8000 để nhập, lưu và xem sản phẩm. Không mở trực tiếp index.html.

Mặc định dùng chung kết nối PostgreSQL trong `Lab3/database.py`, database `ita203_lab3`. Ứng dụng tự tạo bảng `Products`, giữ nguyên bảng `questions`. ID tự tăng; giá và số lượng không âm. Dữ liệu vẫn còn khi khởi động lại.

Để đổi kết nối, cấu hình DATABASE_URL bằng thông tin của bạn:

```powershell
$env:DATABASE_URL = 'postgresql+psycopg2://USER:PASSWORD@localhost:5432/ita203_lab3'
python -m uvicorn lab1.main:app --reload
```

GET / hiển thị trang; POST /products lưu form rồi chuyển về danh sách. GET và POST /api/products dùng JSON. Mở /docs để thử API.

Lab2 và Lab3 được giữ làm tham khảo.

Trong pgAdmin: ita203_lab3 → Schemas → public → Tables → Refresh → Products → View/Edit Data → All Rows.

SQL: `SELECT * FROM public."Products" ORDER BY id;`

## Sửa và xóa mềm

Trong danh sách, bấm **Sửa** để chỉnh thông tin, hoặc **Xóa mềm** để ẩn sản phẩm. Xóa mềm chỉ cập nhật `deleted_at` bằng thời gian xóa, không xóa bản ghi. Khi khởi động, ứng dụng tự bổ sung cột này vào bảng cũ; dữ liệu hiện có được giữ nguyên.

- `PUT /api/products/{id}`: cập nhật đầy đủ thông tin sản phẩm.
- `DELETE /api/products/{id}`: xóa mềm, trả HTTP 204.
- Danh sách trang chủ và API chỉ trả sản phẩm có `deleted_at IS NULL`.
- Sửa hoặc xóa sản phẩm không tồn tại/đã xóa trả HTTP 404.

Trong pgAdmin, dùng `SELECT * FROM public."Products" ORDER BY id;` để xem cả sản phẩm đã xóa. Lọc `WHERE deleted_at IS NULL` để xem sản phẩm đang sử dụng, hoặc `WHERE deleted_at IS NOT NULL` để xem sản phẩm đã xóa mềm.
