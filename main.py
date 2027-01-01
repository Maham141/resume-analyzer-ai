import re
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from io import BytesIO
from pypdf import PdfReader
from fastapi import Depends
from sqlalchemy.orm import Session
from sqlalchemy import select
from database import Base, engine, get_db
from models import Analysis

app = FastAPI(title="AI Resume Analyzer")
Base.metadata.create_all(bind=engine)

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

@app.get("/")
def home():
    return {"message": "AI Resume Analyzer API is running"}

@app.post("/analyze")
def analyze_resume(data: ResumeInput, db: Session = Depends(get_db)):
    found_skills = extract_skills(data.resume_text)  
    record = Analysis(resume_text=data.resume_text, skills_found=found_skills)
    db.add(record)
    db.commit()
    db.refresh(record)           
    return {
        "id": record.id,
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }

@app.post("/match")
def match_resume(data: MatchInput, db: Session = Depends(get_db)):
    resume_skills = extract_skills(data.resume_text)
    job_skills = extract_skills(data.job_description)
    matched_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    match_score = round(len(matched_skills) / len(job_skills) * 100, 2) if job_skills else 0
    record = Analysis(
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
async def analyze_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    reader = PdfReader(BytesIO(content))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    found_skills = extract_skills(text)
    record = Analysis(resume_text=text, skills_found=found_skills)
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
def list_analyses(db: Session = Depends(get_db)):
    records = db.scalars(
        select(Analysis).order_by(Analysis.id.desc())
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