from sqlalchemy import Column, Integer, String, CheckConstraint
from database import Base


class Student(Base):
    __tablename__ = "students"
    __table_args__ = (
       CheckConstraint("age >= 1", name="check_student_age"),
       )

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    course = Column(String, nullable=False)