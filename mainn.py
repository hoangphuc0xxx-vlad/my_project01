from fastapi import FastAPI, Depends
from models import abc
from database import SessionLocal, engine, base
from sqlalchemy.orm import Session

app = FastAPI()

base.metadata.create_all(bind=engine)

@app.get("/")
def read_root():
    return {"message": "Hello phúc"}