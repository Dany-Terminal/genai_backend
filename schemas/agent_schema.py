# schemas/agent_schema.py

from pydantic import BaseModel
from typing import List


class ResumeSchema(BaseModel):
    name: str
    skills: List[str]
    experience: int
    education: str