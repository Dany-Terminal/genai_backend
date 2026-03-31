import pdfplumber
from .base_agent import BaseAgent
from app.schemas.agent_schema import ResumeSchema


class ResumeAgent(BaseAgent):

    def extract_text(self, file_path):
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text

    def fallback_skills(self, text):
        common_skills = ["python", "sql", "machine learning", "docker"]
        return [s for s in common_skills if s in text.lower()]

    def run(self, file_path):

        text = self.extract_text(file_path)

        prompt = f"""
        Extract structured JSON:
        name, skills (list), experience (years), education

        Resume:
        {text}
        """

        response = self.safe_llm_call(prompt)

        data = self.parse_json(response) if response else {}

        # fallback
        if not data.get("skills"):
            data["skills"] = self.fallback_skills(text)

        # validation
        validated = ResumeSchema(**data)

        return validated.dict()