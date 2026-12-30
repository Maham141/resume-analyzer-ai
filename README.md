# AI Resume Analyzer & Job Match Platform

A Python backend project that analyzes resumes, extracts skills, and will match candidates against job descriptions.

Built by Maham Asif, Computer Science student at National Textile University Faisalabad, while learning Python backend development and AI/ML.

## Current Status: Phase 1 Complete

Phase 1 is a FastAPI backend that:

- Accepts resume text through a `POST /analyze` endpoint
- Extracts known technical skills from the text
- Returns the skills found and the total count as JSON
- Includes a `GET /` endpoint to check that the API is running

Example request:

```json
{
  "resume_text": "I know Python, FastAPI, and Machine Learning"
}
```

Example response:

```json
{
  "skills_found": ["python", "fastapi", "machine learning"],
  "total_skills": 3
}
```

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Pydantic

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
- [ ] Phase 2: PDF resume upload and job-description matching with a match score
- [ ] Phase 3: PostgreSQL database and user authentication
- [ ] Phase 4: ML-based matching and dashboard
- [ ] Phase 5: Docker and online deployment

## What I Am Learning

This project is being built in phases to learn Python, REST APIs, backend development, databases, and applied machine learning through one real, growing application.