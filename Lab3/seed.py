"""Them du lieu mau de thu GET /questions va GET /questions/1."""
from database import Base, SessionLocal, engine
from models import Question

Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if db.query(Question).count() == 0:
        db.add_all([
            Question(title="FastAPI la gi?", content="FastAPI la framework Python de xay dung API."),
            Question(title="ORM la gi?", content="ORM anh xa object Python sang bang database."),
        ])
        db.commit()
        print("Da them 2 cau hoi mau.")
    else:
        print("Bang questions da co du lieu; khong them trung.")
