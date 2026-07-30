from pydantic import BaseModel
from typing import List


class JobRequest(BaseModel):
    description: str


class CandidateMatch(BaseModel):
    resume_id: str
    name: str
    skills: str
    match_score: float
    matched_skills: List[str]
    missing_skills: List[str]
    recommendation: str
    ai_analysis: str