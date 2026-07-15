from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from fastapi.middleware.cors import CORSMiddleware
import joblib
import pandas as pd
import numpy as np
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

import models, schemas, auth, database

from contextlib import asynccontextmanager

# Create tables
models.Base.metadata.create_all(bind=database.engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create default admin if not exists
    db = database.SessionLocal()
    admin = db.query(models.User).filter(models.User.username == "admin").first()
    if not admin:
        hashed_password = auth.get_password_hash("admin123")
        new_admin = models.User(username="admin", email="admin@example.com", password_hash=hashed_password, role=models.RoleEnum.Admin)
        db.add(new_admin)
        db.commit()
    db.close()
    yield
    # Shutdown

app = FastAPI(title="Student Performance Prediction API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Load AI Models safely
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
try:
    best_model = joblib.load(os.path.join(MODEL_DIR, "best_model.joblib"))
    scaler = joblib.load(os.path.join(MODEL_DIR, "scaler.joblib"))
    label_encoders = joblib.load(os.path.join(MODEL_DIR, "label_encoders.joblib"))
    feature_names = joblib.load(os.path.join(MODEL_DIR, "feature_names.joblib"))
    model_loaded = True
except Exception as e:
    print(f"Error loading model: {e}")
    model_loaded = False


# Dependency
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = auth.jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        if username is None:
            raise credentials_exception
        token_data = auth.TokenData(username=username, role=role)
    except auth.JWTError:
        raise credentials_exception
    user = db.query(models.User).filter(models.User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user


@app.post("/register", response_model=schemas.UserCreate)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_password = auth.get_password_hash(user.password)
    new_user = models.User(username=user.username, email=user.email, password_hash=hashed_password, role=user.role)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = auth.timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.username, "role": user.role}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer", "role": user.role, "username": user.username}


def get_prediction(input_data: dict):
    if not model_loaded:
        return "Unknown", 0.0, []
        
    try:
        df = pd.DataFrame([input_data])
        
        categorical_cols = ['gender', 'internet_access', 'parental_education', 'family_income', 'extra_curricular_activities']
        for col in categorical_cols:
            if col in df.columns and col in label_encoders:
                try:
                    # Fill None with empty string to avoid encoding errors
                    val = "" if pd.isna(df[col].iloc[0]) or df[col].iloc[0] is None else df[col].iloc[0]
                    df[col] = label_encoders[col].transform([val])[0]
                except:
                    df[col] = 0
                    
        df = df.reindex(columns=feature_names, fill_value=0)
        df = df.fillna(0)
        X_scaled = scaler.transform(df)
        
        prediction_probs = best_model.predict_proba(X_scaled)[0]
        prediction_idx = np.argmax(prediction_probs)
        confidence = float(prediction_probs[prediction_idx] * 100)
        prediction = best_model.classes_[prediction_idx]
        
        suggestions = []
        if prediction in ['Fail', 'Average']:
            if input_data.get('study_hours_per_day') and input_data.get('study_hours_per_day') < 4:
                suggestions.append("Increase study hours by 1-2 hours/day.")
            if input_data.get('attendance_percentage') and input_data.get('attendance_percentage') < 85:
                suggestions.append("Improve attendance above 85%.")
            if input_data.get('sleep_hours') and input_data.get('sleep_hours') < 6:
                suggestions.append("Ensure at least 7-8 hours of sleep for better retention.")
        else:
            suggestions.append("Keep up the good work! Continue with the current study plan.")
            
        return prediction, confidence, suggestions
    except Exception as e:
        print(f"Prediction helper error: {e}")
        return "Unknown", 0.0, []

@app.get("/students", response_model=List[schemas.StudentOut])
def get_students(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    students = db.query(models.Student).all()
    return students

@app.post("/students", response_model=schemas.StudentOut)
def create_student(student: schemas.StudentCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_student = models.Student(**student.dict(), user_id=current_user.id)
    
    # Auto-predict performance category
    pred, conf, sugg = get_prediction(student.dict())
    if pred != "Unknown":
        db_student.performance_category = pred
        
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student

@app.put("/students/{student_id}", response_model=schemas.StudentOut)
def update_student(student_id: int, student: schemas.StudentUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    for key, value in student.dict(exclude_unset=True).items():
        setattr(db_student, key, value)
        
    # Re-predict
    pred, conf, sugg = get_prediction(student.dict(exclude_unset=True))
    if pred != "Unknown":
        db_student.performance_category = pred
        
    db.commit()
    db.refresh(db_student)
    return db_student

@app.delete("/students/{student_id}")
def delete_student(student_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    if current_user.role != 'Admin':
        raise HTTPException(status_code=403, detail="Not authorized")
    
    db_student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not db_student:
        raise HTTPException(status_code=404, detail="Student not found")
    
    db.delete(db_student)
    db.commit()
    return {"detail": "Student deleted"}

@app.post("/predict", response_model=schemas.PredictionResponse)
def predict_performance(request: schemas.PredictionRequest):
    if not model_loaded:
        raise HTTPException(status_code=500, detail="Model is not loaded properly.")
    
    prediction, confidence, suggestions = get_prediction(request.dict())
    if prediction == "Unknown":
        raise HTTPException(status_code=400, detail="Prediction failed due to invalid input data.")
        
    return schemas.PredictionResponse(
        prediction=prediction,
        confidence_score=confidence,
        suggestions=suggestions
    )

@app.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    students = db.query(models.Student).all()
    total_students = len(students)
    if total_students == 0:
        return {"total_students": 0, "avg_attendance": 0, "avg_marks": 0, "distribution": {}}
         
    avg_attendance = sum([s.attendance_percentage for s in students if s.attendance_percentage]) / total_students
    avg_marks = sum([s.final_exam_marks for s in students if s.final_exam_marks]) / total_students
    
    distribution = {}
    for s in students:
        cat = s.performance_category
        if cat:
            distribution[cat] = distribution.get(cat, 0) + 1
            
    return {
        "total_students": total_students,
        "avg_attendance": round(avg_attendance, 2),
        "avg_marks": round(avg_marks, 2),
        "distribution": distribution
    }

@app.post("/chat", response_model=schemas.ChatResponse)
def ai_chat(request: schemas.ChatRequest, current_user: models.User = Depends(get_current_user)):
    msg = request.message.lower()
    reply = "I'm your AI Guidance Counselor. I can help with study plans or analyzing your performance."
    
    if "study plan" in msg or "schedule" in msg:
        reply = "For an effective study plan: Allocate 3-4 hours daily, take short breaks every 45 mins, and prioritize difficult subjects when your energy is highest."
    elif "improve" in msg or "fail" in msg or "low marks" in msg:
        reply = "Don't worry! Consistent effort is key. Make sure your attendance is above 85%, complete all assignments, and reach out to teachers for help in weak areas."
    elif "exam" in msg or "test" in msg:
        reply = "Before exams, practice past papers, review your notes, and ensure you get at least 7-8 hours of sleep!"
    elif "hi" in msg or "hello" in msg:
        reply = f"Hello {current_user.username}! How can I assist you with your academic journey today?"
        
    return {"reply": reply}

@app.post("/send-email")
def send_email(request: schemas.EmailRequest, current_user: models.User = Depends(get_current_user)):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    
    if not smtp_user or not smtp_pass:
        print(f"Simulating email send to {request.email}. SMTP credentials not configured.")
        return {"detail": "Email sent successfully (simulated due to missing credentials)"}

    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_user
        msg['To'] = request.email
        msg['Subject'] = request.subject
        msg.attach(MIMEText(request.body, 'plain'))
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
        server.quit()
        
        return {"detail": "Email sent successfully via SMTP"}
    except Exception as e:
        print(f"Failed to send email: {e}")
        raise HTTPException(status_code=500, detail="Failed to send email")
