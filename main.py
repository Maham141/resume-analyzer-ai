from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="AI Resume Analyzer")

SKILLS = ["python", "fastapi", "django", "postgresql", "sql",
          "machine learning", "pandas", "numpy", "scikit-learn",
          "xgboost", "docker", "git", "github", "rest api",
          "html", "css", "javascript", "flutter"]

class ResumeInput(BaseModel):
    resume_text: str

@app.get("/")
def home():
    return {"message": "AI Resume Analyzer API is running"}

@app.post("/analyze")
def analyze_resume(data: ResumeInput):
    text = data.resume_text.lower()
    found_skills = [skill for skill in SKILLS if skill in text]
    return {
        "skills_found": found_skills,
        "total_skills": len(found_skills),
    }