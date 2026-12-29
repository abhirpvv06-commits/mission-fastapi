from sqlalchemy import Column, Integer, String, CheckConstraint,ForeignKey,Date
from database import Base
from sqlalchemy.orm import relationship



class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
       CheckConstraint("age >= 1", name="check_student_age"),
       )

    id = Column(Integer, primary_key=True)
    email=Column(String,unique=True,nullable=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    phone_number = Column(String, nullable=True)
    enrollments = relationship(
    "Enrollment",
    back_populates="student",
    passive_deletes=True,
    cascade="all, delete"
)
    

class Course(Base):
    __tablename__ ="courses"
   
    id = Column(Integer, primary_key=True)
    course_code = Column(String, nullable=False,unique=True)
    title = Column(String, nullable=False)
    credits = Column(Integer, nullable=True)
    enrollments = relationship(
    "Enrollment",
    back_populates="course",
    passive_deletes=True,
    cascade="all, delete"
)

class Enrollment(Base):
    __tablename__ ="enrollment"
    student_id = Column(
        Integer,
        ForeignKey("students.id", ondelete="CASCADE"),
        primary_key=True
    )

    course_id = Column(
        Integer,
        ForeignKey("courses.id", ondelete="CASCADE"),
        primary_key=True
    )

    enrollment_date = Column(Date, nullable=True)
    student = relationship("Student", back_populates="enrollments")
    course = relationship("Course", back_populates="enrollments")