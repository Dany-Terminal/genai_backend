# schemas/agent_schema.py

from pydantic import BaseModel
from typing import List, Optional


class ResumeSchema(BaseModel):
    name: Optional[str]
    skills: List[str] = []
    experience: Optional[int]
    education: Optional[str]


class SkillMatchSchema(BaseModel):
    match_score: float
    missing_skills: List[str] = []