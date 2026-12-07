from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text

from database import Base


class AIJob(Base):
    """ORM model lưu trạng thái tác vụ AI chạy nền."""

    __tablename__ = "ai_jobs"

    id = Column(Integer, primary_key=True, index=True)
    input_text = Column(Text, nullable=False)
    result_text = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="pending")
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
