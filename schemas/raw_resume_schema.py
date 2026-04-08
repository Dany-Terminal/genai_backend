# schemas/raw_resume_schema.py

from pydantic import BaseModel
from typing import Any, List, Optional


class RawResumeSchema(BaseModel):
    name: Optional[Any] = None
    skills: Optional[Any] = None
    experience: Optional[Any] = None
    education: Optional[Any] = None