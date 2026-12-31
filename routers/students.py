from fastapi import APIRouter, Depends, HTTPException
import logging
from sqlalchemy.exc import SQLAlchemyError
from schemas.student import StudentCreate, StudentResponse,StudentUpdate,MessageResponse
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import get_db
from models import Student as StudentModel
logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/db-students",
    tags=["Database Students"]
)

@router.post(
    "/",
    status_code=201,
    response_model=StudentResponse,
    responses={
        409: {"description": "Student data conflicts with an existing record"},
        500: {"description": "Internal server error"}
    }
)
def create_student(student: StudentCreate, db: Session = Depends(get_db)):
    new_student = StudentModel(
        name=student.name,
        age=student.age,
        email=student.email
    )

    try:
       db.add(new_student)
       db.commit()
       db.refresh(new_student)
       logger.info("Student created successfully: student_id=%s", new_student.id)

    except IntegrityError:
        db.rollback()
        logger.warning("Student creation failed due to a database constraint")
        raise HTTPException(
            status_code=409,
            detail="Student data conflicts with an existing record"
        )

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while creating student")
        raise HTTPException(
            status_code=500,
            detail="Internal server error"
        )

    return new_student
@router.get("/", response_model=list[StudentResponse])
def get_students(db: Session = Depends(get_db)):
    students = db.query(StudentModel).all()

    logger.info("Retrieved %s students", len(students))

    return students


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(student_id: int, db: Session = Depends(get_db)):

    student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if student is None:
        logger.warning("Student not found: student_id=%s", student_id)
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return student

@router.put("/{student_id}", response_model=StudentResponse)
def update_student(student_id: int, student: StudentUpdate, db: Session = Depends(get_db)):
    existing_student = db.query(StudentModel).filter(
        StudentModel.id == student_id
    ).first()

    if existing_student is None:
        logger.warning("Cannot update student: student_id=%s not found",student_id)
        raise HTTPException(
        status_code=404,
        detail="Student not found"
    )
    try:
        existing_student.name = student.name
        existing_student.age = student.age
        existing_student.email = student.email
        db.commit()
        db.refresh(existing_student)
        logger.info("Student updated successfully: student_id=%s", student_id)

    except SQLAlchemyError:
            db.rollback()
            logger.exception("Database error while updating student")
            raise HTTPException(
                status_code=500,
                detail="Internal server error")

    return existing_student

@router.delete("/{student_id}",response_model=MessageResponse)
def delete_student(student_id: int,db: Session = Depends(get_db)):
    student = db.query(StudentModel).filter(
        StudentModel.id == student_id
        ).first()

    if student is None:
        logger.warning("Cannot delete student: student_id=%s not found",student_id)
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )
    try:
        db.delete(student)
        db.commit()
        logger.info("Student deleted successfully: student_id=%s", student_id)

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while deleting student")
        raise HTTPException(
            status_code=500,
            detail="Internal server error")
    return {"message": "Student deleted successfully"}