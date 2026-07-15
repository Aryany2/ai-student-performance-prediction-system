from pydantic import BaseModel, EmailStr
from typing import Optional, List
from models import RoleEnum

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: RoleEnum

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str
    username: str

class StudentBase(BaseModel):
    student_id: str
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None
    attendance_percentage: Optional[float] = None
    study_hours_per_day: Optional[float] = None
    previous_semester_marks: Optional[float] = None
    assignment_score: Optional[float] = None
    quiz_score: Optional[float] = None
    midterm_marks: Optional[float] = None
    final_exam_marks: Optional[float] = None
    participation_score: Optional[float] = None
    internet_access: Optional[bool] = None
    parental_education: Optional[str] = None
    family_income: Optional[str] = None
    sleep_hours: Optional[float] = None
    extra_curricular_activities: Optional[bool] = None

class StudentCreate(StudentBase):
    pass

class StudentUpdate(StudentBase):
    pass

class StudentOut(StudentBase):
    id: int
    performance_category: Optional[str] = None

    class Config:
        orm_mode = True

class PredictionRequest(StudentBase):
    pass

class PredictionResponse(BaseModel):
    prediction: str
    confidence_score: float
    suggestions: List[str]

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

class EmailRequest(BaseModel):
    email: EmailStr
    subject: str
    body: str
