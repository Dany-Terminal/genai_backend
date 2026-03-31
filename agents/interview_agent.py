from .base_agent import BaseAgent


class InterviewAgent(BaseAgent):

    def run(self, profile, job_desc):

        prompt = f"""
        Generate 5 interview questions as a JSON list.

        Profile: {profile}
        Job: {job_desc}
        """

        response = self.safe_llm_call(prompt)

        questions = self.parse_json(response)

        if not questions:
            questions = [
                "Explain your projects",
                "What is REST API?",
                "Explain overfitting"
            ]

        return questions