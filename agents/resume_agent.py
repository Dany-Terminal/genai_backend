# app/agents/resume_agent.py

import pdfplumber
import json
import re

from schemas.agent_schema import ResumeSchema
from schemas.raw_resume_schema import RawResumeSchema


class ResumeAgent:

    def __init__(self, llm):
        self.llm = llm

    # ----------------------------
    # Extract Text
    # ----------------------------
    def extract_text(self, file_path: str) -> str:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text

    # ----------------------------
    # Fallback Skills
    # ----------------------------
    def fallback_skills(self, text: str):
        common = ["python", "sql", "machine learning", "docker"]
        return [s for s in common if s in text.lower()]

    # ----------------------------
    # Parse JSON (robust)
    # ----------------------------
    def parse_json(self, response: str):
        try:
            match = re.search(r"\{.*\}", response, re.DOTALL)
            if match:
                return json.loads(match.group())
            return {}
        except:
            return {}

    # ----------------------------
    # Flatten Skills
    # ----------------------------
    def flatten_skills(self, skills):
        flat = []

        if not skills:
            return flat

        for item in skills:
            if isinstance(item, str):
                flat.append(item)

            elif isinstance(item, dict):
                for v in item.values():
                    if isinstance(v, list):
                        flat.extend(v)
                    elif isinstance(v, str):
                        flat.append(v)

        return list(set(flat))

    # ----------------------------
    # Normalize Education
    # ----------------------------
    def normalize_education(self, education):

        if isinstance(education, str):
            return education

        if isinstance(education, list):
            return ", ".join([str(e) for e in education])

        if isinstance(education, dict):
            return ", ".join([str(v) for v in education.values()])

        return "Not specified"

    # ----------------------------
    # Normalize Experience
    # ----------------------------
    def normalize_experience(self, experience):

        if isinstance(experience, int):
            return experience

        if isinstance(experience, str):
            match = re.search(r"\d+", experience)
            if match:
                return int(match.group())

        if isinstance(experience, dict):
            values = " ".join([str(v) for v in experience.values()])
            match = re.search(r"\d+", values)
            if match:
                return int(match.group())

        if isinstance(experience, list):
            values = " ".join([str(v) for v in experience])
            match = re.search(r"\d+", values)
            if match:
                return int(match.group())

        return 0

    # ----------------------------
    # Normalize Final Data
    # ----------------------------
    def normalize_data(self, data, text):

        skills = self.flatten_skills(data.get("skills"))
        education = self.normalize_education(data.get("education"))
        experience = self.normalize_experience(data.get("experience"))

        return {
            "name": data.get("name") or "Unknown",
            "skills": skills if skills else self.fallback_skills(text),
            "experience": experience,
            "education": education
        }

    # ----------------------------
    # Self-Healing Step
    # ----------------------------
    def self_heal(self, bad_output: str):

        fix_prompt = f"""
        Fix the following output into valid JSON.

        Rules:
        - Must be valid JSON
        - Include: name, skills, experience, education

        Output:
        {bad_output}
        """

        try:
            fixed = self.llm.run(fix_prompt)
            return self.parse_json(fixed)
        except:
            return {}

    # ----------------------------
    # Main Execution
    # ----------------------------
    def run(self, file_path: str):

        text = self.extract_text(file_path)

        prompt = f"""
        Extract structured JSON.

        STRICT RULES:
        - Fields: name, skills, experience, education
        - skills must be a flat list of strings
        - education must be a single string
        - Return ONLY JSON

        Resume:
        {text}
        """

        data = {}

        # 🔁 Retry + self-healing loop
        for _ in range(2):

            response = self.llm.run(prompt)

            data = self.parse_json(response)

            if data:
                break

            data = self.self_heal(response)

            if data:
                break

        # ✅ Step 1: Flexible schema (never fails)
        raw = RawResumeSchema(**data).dict()

        # ✅ Step 2: Normalize
        clean = self.normalize_data(raw, text)

        # ✅ Step 3: Strict schema (pipeline safe)
        return ResumeSchema(**clean).dict()