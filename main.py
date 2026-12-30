import re
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from io import BytesIO
from pypdf import PdfReader

app = FastAPI(title="AI Resume Analyzer")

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
def analyze_resume(data: ResumeInput):
    found_skills = extract_skills(data.resume_text)             
    return {
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }

@app.post("/match")
def match_resume(data: MatchInput):
    resume_skills = extract_skills(data.resume_text)
    job_skills = extract_skills(data.job_description)
    matched_skills = [skill for skill in job_skills if skill in resume_skills]
    missing_skills = [skill for skill in job_skills if skill not in resume_skills]
    match_score = round(len(matched_skills) / len(job_skills) * 100, 2) if job_skills else 0
    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_score": match_score,
    }

@app.post("/analyze-pdf")
async def analyze_pdf(file: UploadFile = File(...)):
    content = await file.read()
    reader = PdfReader(BytesIO(content))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    found_skills = extract_skills(text)
    return {
        "filename": file.filename,
        "pages": len(reader.pages),
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }