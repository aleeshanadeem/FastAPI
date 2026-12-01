
from fastapi import FastAPI, HTTPException
from models import Student

app = FastAPI(
    title="Student Management API",
    description="A REST API to manage student records",
    version="1.0.0"
)

students_db = {}
next_id = 1


# GET all students
@app.get("/students")
def get_students(name: str | None = None):

    students = list(students_db.values())

    if name:
        students = [
            student
            for student in students
            if name.lower() in student["name"].lower()
        ]

    return students


# POST create student
@app.post("/students", status_code=201)
def create_student(student: Student):

    global next_id

    student_data = student.model_dump()
    student_data["id"] = next_id

    students_db[next_id] = student_data

    next_id += 1

    return student_data


# GET one student
@app.get("/students/{student_id}")
def get_student(student_id: int):

    if student_id not in students_db:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return students_db[student_id]


# PUT update student
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    if student_id not in students_db:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    updated_data = student.model_dump()
    updated_data["id"] = student_id

    students_db[student_id] = updated_data

    return updated_data


# DELETE student
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    if student_id not in students_db:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    deleted_student = students_db.pop(student_id)

    return {
        "message": "Student deleted successfully",
        "student": deleted_student
    }
