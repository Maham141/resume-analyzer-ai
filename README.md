# AI Resume Analyzer & Job Match Platform

A Python backend project that analyzes resumes, extracts skills, matches candidates against job descriptions with a match score, and saves every analysis in a PostgreSQL database.

Built by Maham Asif, Computer Science student at National Textile University Faisalabad, while learning Python backend development and AI/ML.

## Current Status: Phase 3A Complete

The FastAPI backend currently provides five endpoints:

- `GET /` — check that the API is running
- `POST /analyze` — extract known technical skills from resume text and save the analysis
- `POST /match` — compare a resume against a job description, return matched skills, missing skills, and a match score, and save the result
- `POST /analyze-pdf` — upload a resume PDF, extract its text, return the skills found, and save the analysis
- `GET /analyses` — view saved analysis history, newest first

Skill matching uses word-boundary matching, so `git` inside `github` and `sql` inside `postgresql` are not counted as separate skills.

Every analysis is stored in PostgreSQL through SQLAlchemy. The database connection string is read from a private `.env` file that is excluded from Git, so no password is stored in the code.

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
  "id": 2,
  "matched_skills": ["python", "fastapi"],
  "missing_skills": ["sql", "docker"],
  "match_score": 50.0
}
```

The `id` is the row number PostgreSQL assigned to the saved analysis. `GET /analyses` returns the saved history with skills, match results, scores, and timestamps.

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Pydantic
- PostgreSQL
- SQLAlchemy
- psycopg
- python-dotenv
- pypdf
- python-multipart

## How to Run Locally

Create a PostgreSQL database named `resume_analyzer`, then create a `.env` file in the project root:

```text
DATABASE_URL=postgresql+psycopg://postgres:YOURPASSWORD@localhost:5432/resume_analyzer
```

Replace `YOURPASSWORD` with your own PostgreSQL password. Never commit the `.env` file.

Then run:

```powershell
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Roadmap

- [x] Phase 1: FastAPI skill-extraction API
- [x] Phase 2: PDF resume upload and job-description matching with a match score
- [x] Phase 3A: PostgreSQL database with saved analyses and history endpoint
- [ ] Phase 3B: User signup, login, and per-user analyses
- [ ] Phase 4: ML-based matching and dashboard
- [ ] Phase 5: Docker and online deployment

## What I Am Learning

This project is being built in phases to learn Python, REST APIs, backend development, databases, authentication, and applied machine learning through one real, growing application.
