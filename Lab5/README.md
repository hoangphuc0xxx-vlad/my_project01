# ITA203 — Lab 5: Tích hợp Mô hình Machine Learning & Giao diện SSR

## 1. Cấu trúc thư mục
- `ml_model.py`: Lớp mô hình phân loại `GaussianIrisModel` (có `fit`, `predict`, `predict_proba`).
- `train_model.py`: Huấn luyện mô hình phân loại hoa Iris và lưu vào `models/iris_model.joblib`.
- `models/iris_model.joblib`: File mô hình đã huấn luyện sẵn bằng `joblib`.
- `schemas.py`: Pydantic schema `IrisFeatures` và `PredictResponse`.
- `templates/predict_form.html`: Giao diện form HTML (Jinja2) cho người dùng nhập 4 thông số.
- `main.py`: Load model khi khởi động (kiểm tra lỗi nếu thiếu/hỏng file), cung cấp cả API JSON và giao diện SSR.

## 2. Chạy ứng dụng (Windows, PowerShell)
```powershell
cd Lab5
..\.venv312\Scripts\Activate.ps1
pip install -r requirements.txt
python train_model.py
fastapi dev main.py
```

## 3. Kiểm thử
- **Giao diện SSR (Bài 3)**: Mở http://127.0.0.1:8000/predict, nhập 4 thông số và bấm **Dự đoán**.
- **API JSON (Bài 2)**:
  - `POST /api/predict` trên Swagger UI (http://127.0.0.1:8000/docs).
  - Hoặc gọi `POST /predict` với header `Content-Type: application/json`:
    ```json
    {
      "sepal_length": 5.1,
      "sepal_width": 3.5,
      "petal_length": 1.4,
      "petal_width": 0.2
    }
    ```
