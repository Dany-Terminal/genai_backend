from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from datetime import datetime
from database.db import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)

    # 🔗 Relation
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)

    # 📁 File info
    file_path = Column(String, nullable=False)


    # 🕒 Timestamps
    submitted_at = Column(DateTime, default=datetime.utcnow)
