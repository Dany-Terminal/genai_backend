# app/agents/interview_agent.py

import json


class InterviewAgent:

    def __init__(self, llm):
        self.llm = llm

    def parse_json(self, response: str):
        try:
            return json.loads(response)
        except:
            return []

    def run(self, profile, job_desc):

        prompt = f"""
        Generate 5 interview questions.

        Profile:
        {profile}

        Job Description:
        {job_desc}

        Return JSON list only.
        """

        response = self.llm.run(prompt)

        questions = self.parse_json(response)

        if not questions:
            questions = [
                "Explain your projects",
                "What is overfitting?",
                "Explain REST API"
            ]

        return questions