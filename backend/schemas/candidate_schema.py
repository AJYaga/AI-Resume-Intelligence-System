from pydantic import BaseModel
from typing import List, Optional


class ResumeInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []


class ResumeUploadResponse(BaseModel):
    resume_id: str
    candidate_id: int
    resume_info: ResumeInfo
    message: str