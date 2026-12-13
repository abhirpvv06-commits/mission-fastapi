from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import Student as StudentModel

router = APIRouter(
    prefix="/db-students",
    tags=["Database Students"]
)
@router.post("/", status_code=201)
def create_student(student: dict, db: Session = Depends(get_db)):
   new_student = StudentModel(
    name=student["name"],
    age=student["age"],
    course=student["course"]
    )
   db.add(new_student)
   db.commit()
   db.refresh(new_student)
   return new_student
@router.get("/")
def get_students(db: Session = Depends(get_db)):
    students = db.query(StudentModel).all()
    return students
@router.get("/{student_id}")
def get_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student

@router.put("/{student_id}")
def update_student(
    student_id: int,
    student: dict,
    db: Session = Depends(get_db)
):
    existing_student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if existing_student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    existing_student.name = student["name"]
    existing_student.age = student["age"]
    existing_student.course = student["course"]

    db.commit()
    db.refresh(existing_student)

    return existing_student
@router.delete("/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    db.delete(student)
    db.commit()

    return {"message": "Student deleted successfully"}