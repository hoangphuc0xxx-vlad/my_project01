from pydantic import BaseModel, Field


class IrisFeatures(BaseModel):
    """Pydantic schema tương ứng với 4 đặc trưng đầu vào của mô hình Iris."""

    sepal_length: float = Field(..., gt=0, le=20, description="Chiều dài đài hoa (cm)")
    sepal_width: float = Field(..., gt=0, le=20, description="Chiều rộng đài hoa (cm)")
    petal_length: float = Field(..., gt=0, le=20, description="Chiều dài cánh hoa (cm)")
    petal_width: float = Field(..., gt=0, le=20, description="Chiều rộng cánh hoa (cm)")


class PredictResponse(BaseModel):
    """Schema kết quả dự đoán trả về dưới dạng JSON."""

    predicted_class: int
    predicted_label: str
    probabilities: dict[str, float]
