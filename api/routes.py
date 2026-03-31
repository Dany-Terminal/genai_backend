# agents/resume_parser_agent.py

import json
from pathlib import Path
from database.db import get_db_connection
from pymongo import MongoClient
import os
import ollama

class ResumeParserAgent:

    def __init__(self, mongo_db_name: str = "ai_parser"):
        self.db_path = Path(__file__).parent.parent / "database" / "recruitment.db"

        # Mongo setup
        MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
        client = MongoClient(MONGO_URI)
        self.mongo_db = client[mongo_db_name]

    # ---------------------------------------------------
    # LLM Resume Parsing (Ollama - Mistral)
    # ---------------------------------------------------
    def parse_resume_text(self, text: str, resume_id: int = None):

        prompt = f"""
Extract structured information from this resume.

Return ONLY valid JSON.
Do NOT include explanation or text outside JSON.

Extract everything useful like:
name, email, phone, skills, experience, education,
projects, certifications, tools, technologies,
achievements, github, linkedin, location, etc.

Resume:
{text}
"""

        # DEBUG PROMPT
        print("\n========== LLM PROMPT ==========\n")
        print(prompt[:2000])
        print("\n================================\n")

        try:
            response = ollama.chat(
                model="mistral",
                messages=[{"role": "user", "content": prompt}],
                options={
                    "temperature": 0,
                    "format": "json"
                }
            )

            response_text = response["message"]["content"]

            # DEBUG RESPONSE
            print("\n======= RAW LLM RESPONSE =======\n")
            print(response_text)
            print("\n================================\n")

            try:
                data = json.loads(response_text)
            except:
                start = response_text.find("{")
                end = response_text.rfind("}") + 1
                if start != -1 and end != -1:
                    data = json.loads(response_text[start:end])
                else:
                    raise ValueError("Invalid JSON from LLM")

        except Exception as e:
            print("LLM parsing failed:", e)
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

        import pdfplumber

        text = ""

        if file_path.suffix.lower() == ".pdf":
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
        else:
            text = file_path.read_text()

        return self.parse_resume_text(text, resume_id)

    # ---------------------------------------------------
    # Parse resume by ID from SQL
    # ---------------------------------------------------
    def parse_resume(self, resume_id: int):
        conn = get_db_connection(self.db_path)
        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT file_path FROM resumes WHERE id=?",
                (resume_id,)
            )
            row = cursor.fetchone()

            if not row:
                raise ValueError(f"Resume with id {resume_id} not found")

            file_path = Path(row[0])

            return self.process_resume_file(file_path, resume_id)

        finally:
            conn.close()
