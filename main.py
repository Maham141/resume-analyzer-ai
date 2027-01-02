import re
from fastapi import FastAPI, UploadFile, File, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from io import BytesIO
from pypdf import PdfReader
from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, get_db
from models import Analysis, User
from auth import create_access_token, decode_access_token, hash_password, verify_password
from fastapi.security import  HTTPAuthorizationCredentials, HTTPBearer
from ml import text_similarity

app = FastAPI(title="AI Resume Analyzer")
Base.metadata.create_all(bind=engine)

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme), db: Session = Depends(get_db)
) -> User:
    user_id = decode_access_token(credentials.credentials)
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

SKILLS = ["python", "fastapi", "django", "postgresql", "sql",
          "machine learning", "pandas", "numpy", "scikit-learn",
          "xgboost", "docker", "git", "github", "rest api",
          "html", "css", "javascript", "flutter"]

def extract_skills(text):
    text = text.lower()
    return [skill for skill in SKILLS if re.search(rf"\b{re.escape(skill)}\b", text)]

class ResumeInput(BaseModel):
    resume_text: str
class MatchInput(BaseModel):
    resume_text: str
    job_description: str

class SignupInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

class LoginInput(BaseModel):
    email: EmailStr
    password: str

@app.get("/")
def home():
    return {"message": "AI Resume Analyzer API is running"}

@app.post("/analyze")
def analyze_resume(data: ResumeInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    found_skills = extract_skills(data.resume_text)  
    record = Analysis(user_id=current_user.id, resume_text=data.resume_text, skills_found=found_skills)
    db.add(record)
    db.commit()
    db.refresh(record)           
    return {
        "id": record.id,
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }

@app.post("/match")
def match_resume(data: MatchInput, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    resume_skills = extract_skills(data.resume_text)
    job_skills = extract_skills(data.job_description)
    matched_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    match_score = round(len(matched_skills) / len(job_skills) * 100, 2) if job_skills else 0
    record = Analysis( user_id=current_user.id,
        resume_text=data.resume_text,
        job_description=data.job_description,
        skills_found=resume_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_score=match_score
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_score": match_score,
    }

@app.post("/analyze-pdf")
async def analyze_pdf(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    content = await file.read()
    reader = PdfReader(BytesIO(content))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    found_skills = extract_skills(text)
    record = Analysis(user_id=current_user.id, resume_text=text, skills_found=found_skills)
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "filename": file.filename,
        "pages": len(reader.pages),
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }

@app.get("/analyses")
def list_analyses(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    records = db.scalars(
        select(Analysis).where(Analysis.user_id == current_user.id).order_by(Analysis.id.desc())
    ).all()
    return [
        {
            "id": record.id,
            "skills_found": record.skills_found,
            "matched_skills": record.matched_skills,
            "missing_skills": record.missing_skills,
            "match_score": record.match_score,
            "created_at": record.created_at.isoformat(),
        }
        for record in records
    ]

@app.post("/auth/signup", status_code=status.HTTP_201_CREATED)
def signup(data: SignupInput, db: Session = Depends(get_db)):
    email = data.email.lower()
    existing_user = db.scalar(select(User).where(User.email == email))
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )
    user = User(email=email, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "email": user.email}

@app.post("/auth/login")
def login(data: LoginInput, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
    }

@app.post("/match-ml")
def match_ml(
    data: MatchInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resume_skills = extract_skills(data.resume_text)
    job_skills = extract_skills(data.job_description)
    matched_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    skill_score = (
        round(len(matched_skills) / len(job_skills) * 100, 2) if job_skills else 0
    )
    similarity_score = text_similarity(data.resume_text, data.job_description)
    record = Analysis(
        user_id=current_user.id,
        resume_text=data.resume_text,
        job_description=data.job_description,
        skills_found=resume_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        match_score=similarity_score,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "skill_score": skill_score,
        "similarity_score": similarity_score,
    }