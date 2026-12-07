from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class ProductBase(BaseModel):
    """Schema dùng chung các trường dữ liệu đầu vào cho sản phẩm."""

    name: str = Field(..., min_length=1, description="Tên sản phẩm")
    price: float = Field(..., ge=0, description="Giá sản phẩm (>= 0)")
    quantity: int = Field(..., ge=0, description="Số lượng tồn kho (>= 0)")
    description: Optional[str] = Field(default=None, description="Mô tả sản phẩm")


class ProductCreate(ProductBase):
    """
    Pydantic schema dùng khi tạo mới sản phẩm (POST /products).

    Tách riêng khỏi ORM model Product để:
    - Kiểm tra và validate dữ liệu đầu vào từ client (kiểu dữ liệu, ràng buộc >= 0).
    - Không cho phép client tự truyền các trường nội bộ do DB quản lý như `id`.
    - Tránh lộ các cột nhạy cảm hoặc không cần thiết trong DB ra API.
    """


class ProductUpdate(ProductBase):
    """Pydantic schema dùng khi cập nhật toàn bộ sản phẩm (PUT /products/{product_id})."""


class ProductResponse(ProductBase):
    """Pydantic schema trả dữ liệu sản phẩm từ DB về client."""

    id: int

    model_config = ConfigDict(from_attributes=True)
