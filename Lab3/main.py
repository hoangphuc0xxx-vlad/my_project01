from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session
from database import Base, SessionLocal, engine
from models import Question

# PostgreSQL va database ita203_lab3 phai ton tai truoc khi chay.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ITA203 - Lab 3")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/questions")
def get_questions(db: Session = Depends(get_db)):
    return db.query(Question).all()

@app.get("/questions/{question_id}")
def get_question(question_id: int, db: Session = Depends(get_db)):
    question = db.query(Question).filter(Question.id == question_id).first()
    if question is None:
        raise HTTPException(status_code=404, detail="Question not found")
    return question
