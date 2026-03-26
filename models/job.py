from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from database.db import Base

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    company_name = Column(String)
    role = Column(String)
    salary_range = Column(Integer)
    required_skills = Column(Text)  # JSON string
    nice_to_have_skills = Column(Text)  # JSON string
    description = Column(Text)
    employment_type = Column(String)
    experience_required = Column(Integer)
    location = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
