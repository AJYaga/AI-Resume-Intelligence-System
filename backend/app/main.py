# backend/app/main.py

from fastapi import FastAPI, UploadFile, File
import shutil
import os

from backend.services.resume_parser import extract_text_from_pdf_ocr
from backend.services.resume_info_extractor import extract_resume_info

from backend.embeddings.embedding_model import embedding_model
from backend.vector_db.chroma_store import chroma_store

from backend.services.matching_service import match_job_description

from backend.database.connection import get_db
from backend.database.models import Candidate
from sqlalchemy.orm import Session
from fastapi import Depends

from typing import List
from backend.utils.logger import logger

from backend.schemas.candidate_schema import ResumeUploadResponse
from backend.schemas.job_schema import (
    JobRequest,
    CandidateMatch
)

app = FastAPI(
    title="AI Resume Intelligence System",
    description="Upload PDF resumes and extract structured info (name, email, phone, skills).",
    version="1.0.0"
)

# Ensure uploads folder exists
UPLOAD_FOLDER = "backend/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.get("/")
def home():
    return {"message": "AI Resume Intelligence API is running"}

@app.post(
    "/extract-info",
    response_model=ResumeUploadResponse
)
async def extract_info(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Save uploaded resume
    file_location = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    # OCR extraction
    text = extract_text_from_pdf_ocr(
        file_location
    )

    # Extract information
    info = extract_resume_info(
        text
    )

    # Generate AI embedding
    profile_text = f"""
    Skills:
    {','.join(info['skills'])}

    Name:
    {info['name']}

    Experience:
    {text}
    """


    embedding = embedding_model.generate_embedding(
        profile_text
    )

    existing_candidate = db.query(
        Candidate
    ).filter(
        Candidate.email == info.get("email")
    ).first()


    if existing_candidate:

        candidate = existing_candidate

        candidate.name = info.get("name")
        candidate.phone = info.get("phone")
        candidate.skills = ",".join(
            info.get("skills", [])
        )
        candidate.resume_filename = file.filename

        db.commit()
        db.refresh(candidate)


    else:

        candidate = Candidate(
            name=info.get("name"),
            email=info.get("email"),
            phone=info.get("phone"),
            skills=",".join(
                info.get("skills", [])
            ),
            resume_filename=file.filename
        )

        db.add(candidate)
        db.commit()
        db.refresh(candidate)

    resume_id = str(candidate.id)

    chroma_store.add_resume(
        resume_id=resume_id,
        embedding=embedding,
        metadata={
            "candidate_id": candidate.id,
            "name": info["name"],
            "email": info["email"],
            "phone": info["phone"],
            "skills": ",".join(info["skills"])
        }
    )

    return {
        "resume_id": resume_id,
        "candidate_id": candidate.id,
        "resume_info": info,
        "message": "Resume processed and stored successfully"
    }

from pydantic import BaseModel

@app.post(
    "/match-job",
    response_model=List[CandidateMatch]
)
def match_job(
    request: JobRequest
):
    results = match_job_description(
        request.description
    )

    return results