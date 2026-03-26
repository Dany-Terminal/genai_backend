from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from pathlib import Path
from uuid import uuid4
from datetime import datetime
from sqlalchemy.orm import Session
import json

from database.db import SessionLocal
from models.resume import Resume
from models.job import Job

from agents.resume_parser_agent import ResumeParserAgent
from agents.jd_matcher_agent import JDMatcherAgent

router = APIRouter()

# Directory setup
BASE_DIR = Path(__file__).resolve().parent.parent


# ----------------------------
# Upload Resume
# ----------------------------
@router.post("/upload_resume")
async def upload_resume(
    job_id: int = Form(...),
    file: UploadFile = File(..., description="Upload a PDF resume")
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    db: Session = SessionLocal()

    try:
        # ---------------------------------------------------
        # Check if job exists
        # ---------------------------------------------------
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")

        # ---------------------------------------------------
        # Job folder path
        # ---------------------------------------------------
        job_dir = BASE_DIR / "data" / str(job_id)

        # Safety (in case folder missing)
        job_dir.mkdir(parents=True, exist_ok=True)

        # ---------------------------------------------------
        # Save file inside job folder
        # ---------------------------------------------------
        unique_filename = f"{uuid4().hex}_{file.filename}"
        file_path = job_dir / unique_filename

        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())

        # ---------------------------------------------------
        # Store in DB
        # ---------------------------------------------------
        resume_entry = Resume(
            job_id=job_id,
            file_path=str(file_path),
            submitted_at=datetime.utcnow()
        )

        db.add(resume_entry)
        db.commit()
        db.refresh(resume_entry)

        return {
            "message": "Resume uploaded successfully",
            "resume_id": resume_entry.id,
            "job_id": job_id,
            "file_path": str(file_path),
            "filename": file.filename
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()

# ----------------------------
# Submit Job
# ----------------------------
@router.post("/submit_job")
async def submit_job(
    company_name: str = Form(...),
    role: str = Form(...),
    salary_range: int = Form(...),
    required_skills: str = Form(...),
    nice_to_have_skills: str = Form(None),
    description: str = Form(...),
    employment_type: str = Form(...),
    experience_required: int = Form(...),
    location: str = Form(...)
):
    db = SessionLocal()

    try:
        required_skills_list = [s.strip() for s in required_skills.split(",") if s.strip()]
        nice_to_have_skills_list = (
            [s.strip() for s in nice_to_have_skills.split(",")] if nice_to_have_skills else []
        )

        job = Job(
            company_name=company_name,
            role=role,
            salary_range=salary_range,
            required_skills=json.dumps(required_skills_list),
            nice_to_have_skills=json.dumps(nice_to_have_skills_list),
            description=description,
            employment_type=employment_type,
            experience_required=experience_required,
            location=location
        )

        db.add(job)
        db.commit()
        db.refresh(job)

        # ---------------------------------------------------
        # Create folder for this job
        # ---------------------------------------------------
        job_dir = BASE_DIR / "data" / str(job.id)
        job_dir.mkdir(parents=True, exist_ok=True)

        return {
            "message": "Job stored successfully",
            "job_id": job.id,
            "folder_created": str(job_dir)
        }

    finally:
        db.close()

# ----------------------------
# Parse Resume (Agent)
# ----------------------------
@router.post("/parse_resume/{resume_id}")
async def parse_resume(resume_id: int):

    try:
        agent = ResumeParserAgent()
        result = agent.parse_resume(resume_id)

        return {
            "message": "Resume parsed successfully",
            "data": result
        }

    except Exception as e:
        return {"error": str(e)}


# ----------------------------
# Match Candidate with Job
# ----------------------------
@router.post("/match_candidate/{resume_id}/{job_id}")
async def match_candidate(resume_id: int, job_id: int):

    try:
        agent = JDMatcherAgent()
        result = agent.match(resume_id, job_id)

        return {
            "message": "Candidate evaluated successfully",
            "score": result
        }

    except Exception as e:
        return {"error": str(e)}
