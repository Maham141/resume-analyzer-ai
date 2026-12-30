# AI Resume Analyzer & Job Match Platform

A Python backend project that analyzes resumes, extracts skills, and matches candidates against job descriptions with a match score.

Built by Maham Asif, Computer Science student at National Textile University Faisalabad, while learning Python backend development and AI/ML.

## Current Status: Phase 2 Complete

The FastAPI backend currently provides four endpoints:

- `GET /` — check that the API is running
- `POST /analyze` — extract known technical skills from resume text
- `POST /match` — compare a resume against a job description and return matched skills, missing skills, and a match score
- `POST /analyze-pdf` — upload a resume PDF, extract its text, and return the skills found

Skill matching uses word-boundary matching, so `git` inside `github` and `sql` inside `postgresql` are not counted as separate skills.

Example match request:

```json
{
  "resume_text": "I know Python, FastAPI, PostgreSQL, GitHub, and Machine Learning",
  "job_description": "We need Python, FastAPI, Docker, and SQL"
}
```

Example match response:

```json
{
  "matched_skills": ["python", "fastapi"],
  "missing_skills": ["sql", "docker"],
  "match_score": 50.0
}
```

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Pydantic
- pypdf
- python-multipart

## How to Run Locally

```powershell
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Roadmap

- [x] Phase 1: FastAPI skill-extraction API
- [x] Phase 2: PDF resume upload and job-description matching with a match score
- [ ] Phase 3: PostgreSQL database and user authentication
- [ ] Phase 4: ML-based matching and dashboard
- [ ] Phase 5: Docker and online deployment

## What I Am Learning

This project is being built in phases to learn Python, REST APIs, backend development, databases, and applied machine learning through one real, growing application.