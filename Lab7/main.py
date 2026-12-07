import os
import time
from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, status
from sqlalchemy.orm import Session

from database import Base, SessionLocal, engine
from models import AIJob
from schemas import (
    JobStatusResponse,
    SummarizeAsyncResponse,
    SummarizeRequest,
    SummarizeSyncResponse,
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ITA203 - Lab 7: BackgroundTasks & Async Job Tracking")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _get_delay_seconds() -> float:
    return float(os.getenv("SUMMARIZE_DELAY_SECONDS", "10"))


def _simulate_ai_summarize(text: str) -> str:
    """Mô phỏng tác vụ AI tóm tắt văn bản mất nhiều thời gian."""
    time.sleep(_get_delay_seconds())
    cleaned = " ".join(text.strip().split())
    words = cleaned.split(" ")
    if len(words) <= 15:
        return f"Tóm tắt: {cleaned}"
    return f"Tóm tắt: {' '.join(words[:15])}..."


def process_summarize_job(job_id: int) -> None:
    """Hàm chạy nền: mở DB session riêng, xử lý AI và cập nhật status -> done."""
    db = SessionLocal()
    try:
        job = db.query(AIJob).filter(AIJob.id == job_id).first()
        if job is None:
            return
        summary = _simulate_ai_summarize(job.input_text)
        job.result_text = summary
        job.status = "done"
        db.commit()
    finally:
        db.close()


@app.post("/summarize", response_model=SummarizeSyncResponse)
def summarize_sync(payload: SummarizeRequest):
    """
    Bài 1: Endpoint đồng bộ (blocking).
    Request sẽ bị treo trong 10 giây trước khi trả kết quả về client.
    """
    start = time.perf_counter()
    summary = _simulate_ai_summarize(payload.text)
    elapsed = round(time.perf_counter() - start, 2)
    return SummarizeSyncResponse(summary=summary, elapsed_seconds=elapsed)


@app.post(
    "/summarize_async",
    response_model=SummarizeAsyncResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def summarize_async(
    payload: SummarizeRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """
    Bài 2: Tách tác vụ nặng sang BackgroundTasks và trả về job_id ngay lập tức.
    """
    job = AIJob(input_text=payload.text, status="pending")
    db.add(job)
    db.commit()
    db.refresh(job)

    background_tasks.add_task(process_summarize_job, job.id)
    return SummarizeAsyncResponse(job_id=job.id, status=job.status)


@app.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: int, db: Session = Depends(get_db)):
    """Bài 3: Kiểm tra trạng thái và kết quả của job theo ID."""
    job = db.query(AIJob).filter(AIJob.id == job_id).first()
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    return JobStatusResponse(
        job_id=job.id,
        status=job.status,
        result_text=job.result_text,
        created_at=job.created_at,
    )
