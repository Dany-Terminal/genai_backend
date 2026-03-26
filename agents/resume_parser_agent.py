# agents/resume_parser_agent.py

import json
from pathlib import Path
from services.llm_service import llm
from database.db import get_db_connection
from pymongo import MongoClient
import os

RESUME_DIR = Path(__file__).parent.parent / "data" / "resumes"

class ResumeParserAgent:
    def __init__(self, mongo_db_name: str = "ai_parser"):
        self.db_path = Path(__file__).parent.parent / "database" / "recruitment.db"

        MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        client = MongoClient(MONGO_URI)
        self.mongo_db = client[mongo_db_name]

    # ---------------------------------------------------
    # LLM Resume Parsing
    # ---------------------------------------------------
    def parse_resume_text(self, text: str, resume_id: int = None):

        prompt = f"""
You are an expert resume analysis assistant.

Analyze the resume and extract **all useful information** from it.

Do NOT restrict yourself to predefined fields.

Extract anything relevant such as:
- name
- email
- phone
- skills
- experience
- education
- certifications
- internships
- projects
- tools
- technologies
- achievements
- github
- linkedin
- location
- or any other meaningful information found.

Return ONLY valid JSON.
Do not return any remark or suggestions.


Resume text:
{text}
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
            print("JSON parsing failed:", e)
            data = {}

        # ---------------------------------------------------
        # Store FULL LLM output in Mongo
        # ---------------------------------------------------
        self.mongo_db.resume_parsing.insert_one({
            "resume_id": resume_id,
            "parsed_resume": data
        })

        return data

    # ---------------------------------------------------
    # Process Resume File
    # ---------------------------------------------------
    def process_resume_file(self, file_path: Path, resume_id: int = None):
        from PyPDF2 import PdfReader

        text = ""
        if file_path.suffix.lower() == ".pdf":
            reader = PdfReader(str(file_path))
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        else:
            text = file_path.read_text()

        parsed_data = self.parse_resume_text(text, resume_id)
        return parsed_data

    # ---------------------------------------------------
    # Parse resume by ID from SQL
    # ---------------------------------------------------
    def parse_resume(self, resume_id: int):
        conn = get_db_connection(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute("SELECT file_path FROM resumes WHERE id=?", (resume_id,))
            row = cursor.fetchone()
            if not row:
                raise ValueError(f"Resume with id {resume_id} not found")
            file_path = Path(row[0])
            return self.process_resume_file(file_path, resume_id)
        finally:
            conn.close()
