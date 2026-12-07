from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Văn bản cần tóm tắt")


class SummarizeSyncResponse(BaseModel):
    summary: str
    elapsed_seconds: float


class SummarizeAsyncResponse(BaseModel):
    job_id: int
    status: str


class JobStatusResponse(BaseModel):
    job_id: int
    status: str
    result_text: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
