import logging
from logging_config import setup_logging
from pydantic import BaseModel
from routers.students import router as students_router
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from database import engine, Base, get_db
from sqlalchemy.orm import Session
from fastapi import Depends
from sqlalchemy import text

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI()

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    logger.warning("Database integrity constraint violation")

    return JSONResponse(
        status_code=409,
        content={
            "detail": "Student data conflicts with an existing record"
        }
    )

@app.exception_handler(SQLAlchemyError)
async def database_error_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("Unhandled database error")

    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error"
        }
    )



logger.info("FastAPI application initialized")

app.include_router(students_router)

app.include_router(
    students_router,
    prefix="/api/v1"
)

# Base.metadata.create_all(bind=engine)


class Girl(BaseModel):
    name: str
    age: int
    complexion: str
    nature: str
    Bumtype: str | None = None


class Student(BaseModel):
    name: str
    age: int
    course: str


@app.get("/")
def home():
    logger.info("Home endpoint was accessed")
    return {"message": "Welcome to my first API"}


@app.get("/about")
def about():
    return {
        "project": "AI Engineering",
        "mission": "Mission 01",
        "framework": "FastAPI"
    }


@app.get("/student")
def about():
    return {
        "name": "Abhishek Roy",
        "branch": "CSAI",
        "Role": "AI Engg",
        "phase": "1"
    }


@app.get("/skills")
def about():
    return {
        "python": "Intermediate",
        "C++": "Intermediate",
        "ML": "Intermediate not an Expert",
        "flask": "NIL Knowledge"
    }


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "Healthy",
            "database": "Connected"
        }
    except Exception:
        logger.exception("Database health check failed")
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


@app.post("/girl", status_code=201)
def create_girlfriend(girl: Girl):
    return {
        "message": "Registration successful",
        "girl": girl
    }


@app.get("/product/{product_id}")
def get_product(product_id: int):
    return {
        "product_id": 2179,
        "message": "Product found"
    }


@app.get("/students")
def get_students(course: str, limit: int = 10):
    return {
        "course": course,
        "limit": limit
    }


@app.get("/student/{student_id}")
def get_student(student_id: int):

    if student_id != 2179:
        logger.warning("Student not found: student_id=%s", student_id)
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "id": 2179,
        "name": "Roy",
        "course": "AI Engineering"
    }


students = {
    2179: {
        "id": 1,
        "name": "Roy",
        "age": 18,
        "course": "AI Engineering"
    }
}


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    if student_id not in students:
       logger.warning("Cannot update student: student_id=%s not found",student_id)
       raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    students[student_id] = {
        "id": student_id,
        "name": student.name,
        "age": student.age,
        "course": student.course
    }

    return {
        "message": "Student updated successfully",
        "student": students[student_id]
    }


@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    if student_id not in students:
       logger.warning("Cannot delete student: student_id=%s not found",student_id)
       raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    del students[student_id]

    return {
        "message": "Student deleted successfully"
    }


@app.post("/db-test")
def db_test(db: Session = Depends(get_db)):
    return {"message": "Database session connected successfully"}
