from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, Enum
from sqlalchemy.orm import relationship
import enum
from database import Base

class RoleEnum(str, enum.Enum):
    Admin = "Admin"
    Teacher = "Teacher"
    Student = "Student"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(Enum(RoleEnum), nullable=False)

    students = relationship("Student", back_populates="user")

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    age = Column(Integer)
    gender = Column(String(20))
    attendance_percentage = Column(Float)
    study_hours_per_day = Column(Float)
    previous_semester_marks = Column(Float)
    assignment_score = Column(Float)
    quiz_score = Column(Float)
    midterm_marks = Column(Float)
    final_exam_marks = Column(Float)
    participation_score = Column(Float)
    internet_access = Column(Boolean)
    parental_education = Column(String(100))
    family_income = Column(String(50))
    sleep_hours = Column(Float)
    extra_curricular_activities = Column(Boolean)
    performance_category = Column(String(20))
    user_id = Column(Integer, ForeignKey("users.id"))

    user = relationship("User", back_populates="students")
