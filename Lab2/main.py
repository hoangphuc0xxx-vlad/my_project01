from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="ITA203 - Lab 2")

# Du lieu gia lap, se mat khi khoi dong lai server.
students = [
    {"id": 1, "name": "Nguyen Van An"},
    {"id": 2, "name": "Tran Thi Binh"},
    {"id": 3, "name": "Le Minh Chau"},
]

class Student(BaseModel):
    name: str
    age: int

@app.get("/")
def home():
    return {"message": "Hello FastAPI"}

@app.get("/students")
def get_students(page: int = Query(1, ge=1), limit: int = Query(10, ge=1)):
    start = (page - 1) * limit
    end = start + limit
    return students[start:end]

@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")

@app.post("/students", status_code=201)
def create_student(student: Student):
    new_id = max((item["id"] for item in students), default=0) + 1
    new_student = {"id": new_id, **student.model_dump()}
    students.append(new_student)
    return {"message": "Student created successfully", "student": new_student}
