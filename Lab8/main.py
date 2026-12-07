from contextlib import asynccontextmanager
import os
from pathlib import Path
from secrets import compare_digest

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from openai import OpenAI
from pydantic import BaseModel, Field

from logger_config import setup_logger

ROOT_DIR = Path(__file__).resolve().parent.parent
LAB8_DIR = Path(__file__).resolve().parent

# Load biến môi trường từ .env ở thư mục gốc (override=False để env shell vẫn ưu tiên nếu đặt)
load_dotenv(ROOT_DIR / ".env")

logger = setup_logger(LAB8_DIR / "app.log")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def get_api_key(api_key: str | None = Security(api_key_header)) -> str:
    """Kiểm tra header X-API-Key gửi lên từ client."""
    expected_key = os.getenv("API_SECRET_KEY", "").strip()
    if not expected_key:
        logger.error("API_SECRET_KEY chưa được cấu hình trong biến môi trường")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Server API key is not configured",
        )
    if not api_key or not compare_digest(api_key, expected_key):
        logger.error("Truy cập bị từ chối: X-API-Key không hợp lệ hoặc bị thiếu")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Could not validate API Key",
        )
    return api_key


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Ứng dụng khởi động - ITA203 Lab 8 đã sẵn sàng")
    yield
    logger.info("Ứng dụng đang tắt")


app = FastAPI(
    title="ITA203 - Lab 8: Env Config, API Key Auth & Logging",
    lifespan=lifespan,
)


class PredictInput(BaseModel):
    features: list[float] = Field(..., min_length=1, description="Danh sách đặc trưng số")


class ChatInput(BaseModel):
    prompt: str = Field(..., min_length=1, description="Nội dung câu hỏi gửi tới AI")


@app.get("/health")
def health_check():
    """Endpoint công khai kiểm tra trạng thái server."""
    logger.info("Người dùng truy cập vào endpoint /health")
    return {
        "status": "ok",
        "env_loaded": bool(os.getenv("API_SECRET_KEY")),
        "db_password_configured": bool(os.getenv("DB_PASSWORD")),
    }


@app.post("/predict")
def protected_predict(
    payload: PredictInput,
    _api_key: str = Depends(get_api_key),
):
    """Endpoint dự đoán được bảo vệ bằng X-API-Key."""
    logger.info("Người dùng truy cập vào endpoint /predict")
    score = round(sum(payload.features) / len(payload.features), 4)
    return {
        "prediction": "positive" if score >= 0.5 else "negative",
        "score": score,
    }


@app.post("/chat")
def protected_chat(
    payload: ChatInput,
    _api_key: str = Depends(get_api_key),
):
    """Endpoint AI chat được bảo vệ bằng X-API-Key và gọi OpenAI API qua .env."""
    logger.info("Người dùng truy cập vào endpoint /chat")

    if os.getenv("MOCK_LLM", "false").lower() == "true":
        return {"reply": f"[Mock AI] Đã xử lý prompt: {payload.prompt}"}

    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not openai_key or openai_key.startswith("your-"):
        logger.error("Lỗi gọi AI API: Chưa cấu hình OPENAI_API_KEY hợp lệ trong .env")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OPENAI_API_KEY is not configured",
        )

    try:
        client = OpenAI(api_key=openai_key)
        completion = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[{"role": "user", "content": payload.prompt}],
        )
        reply = completion.choices[0].message.content or ""
        return {"reply": reply}
    except Exception as exc:
        logger.error("Lỗi gọi AI API: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI API error: {exc}",
        )
