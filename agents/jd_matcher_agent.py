# agents/jd_matcher_agent.py

import json
from pathlib import Path
from services.llm_service import llm
from database.db import get_db_connection
from pymongo import MongoClient
import os

REQUIRED_KEYS = [
    "match_score",
    "skill_match",
    "experience_match",
    "education_match",
    "missing_skills",
    "strengths",
    "final_verdict"
]

class JDMatcherAgent:

    def __init__(
        self,
        mongo_resume_db_name: str = "ai_parser",  # MongoDB where resumes are stored
        mongo_score_db_name: str = "ai_scoring"   # MongoDB where scoring will be stored
    ):
        self.db_path = Path(__file__).parent.parent / "database" / "recruitment.db"

        # Mongo setup
        MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        client = MongoClient(MONGO_URI)
        self.mongo_resume_db = client[mongo_resume_db_name]  # for fetching parsed resumes
        self.mongo_score_db = client[mongo_score_db_name]    # for storing LLM scoring

    # ---------------------------------------------------
    # Fetch candidate parsed resume from Mongo
    # ---------------------------------------------------
    def get_candidate(self, candidate_id: int):
        # Fetch the most recent parsed resume for this candidate
        doc = self.mongo_resume_db.resume_parsing.find_one(
            {"resume_id": candidate_id},
            sort=[("_id", -1)]
        )

        if not doc:
            raise ValueError(f"No parsed resume found for candidate_id {candidate_id}")

        # Add candidate_id to the dict for LLM prompt
        candidate_data = doc.get("parsed_resume", {})
        candidate_data["id"] = candidate_id

        return candidate_data

    # ---------------------------------------------------
    # Fetch job from SQLite
    # ---------------------------------------------------
    def get_job(self, job_id: int):
        conn = get_db_connection(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, role, company_name, description, required_skills, nice_to_have_skills,
                   experience_required, location
            FROM jobs WHERE id=?
            """,
            (job_id,)
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise ValueError(f"Job with id {job_id} not found")

        return {
            "id": row[0],
            "role": row[1],
            "company": row[2],
            "description": row[3],
            "required_skills": json.loads(row[4]) if row[4] else [],
            "nice_to_have_skills": json.loads(row[5]) if row[5] else [],
            "experience_required": row[6],
            "location": row[7]
        }

    # ---------------------------------------------------
    # Call LLM to compare resume and job
    # ---------------------------------------------------
    def compare_resume_jd(self, candidate_data: dict, job_data: dict) -> dict:

        prompt = f"""
You are an AI recruitment assistant.

Compare the candidate profile with the job description and produce a hiring score.

Return ONLY valid JSON.

Include any relevant metrics like:
- match_score
- skill_match
- experience_match
- education_match
- missing_skills
- strengths
- final_verdict
-final_score (out of 10)

Job Details:
{json.dumps(job_data, indent=2)}

Candidate Details:
{json.dumps(candidate_data, indent=2)}
"""

        # DEBUG PROMPT
        print("\n========== LLM PROMPT ==========\n")
        print(prompt)
        print("\n================================\n")

        try:
            response_text = llm.run(prompt)

            # DEBUG RESPONSE
            print("\n======= RAW LLM RESPONSE =======\n")
            print(response_text)
            print("\n================================\n")

            # Remove markdown if present
            if "```" in response_text:
                parts = response_text.split("```")
                response_text = parts[1] if len(parts) > 1 else parts[0]

            start = response_text.find("{")
            end = response_text.rfind("}") + 1

            if start == -1 or end == -1:
                raise ValueError("No JSON found in LLM response")

            cleaned_json = response_text[start:end]
            data = json.loads(cleaned_json)

        except Exception as e:
            print("LLM comparison error:", e)
            data = {}

        # Guarantee required fields exist
        for key in REQUIRED_KEYS:
            if key not in data:
                data[key] = None

        # ---------------------------------------------------
        # Store full LLM output in Mongo
        # ---------------------------------------------------
        self.mongo_score_db.candidate_scoring.insert_one({
            "candidate_id": candidate_data.get("id"),
            "job_id": job_data.get("id"),
            "score_data": data
        })

        return data

    # ---------------------------------------------------
    # Main pipeline
    # ---------------------------------------------------
    def match(self, candidate_id: int, job_id: int):
        candidate_data = self.get_candidate(candidate_id)
        job_data = self.get_job(job_id)

        score = self.compare_resume_jd(candidate_data, job_data)
        return score
