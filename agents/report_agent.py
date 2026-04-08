# app/agents/report_agent.py


class ReportAgent:

    def __init__(self, llm):
        self.llm = llm

    def run(self, profile, score, decision):

        prompt = f"""
        Generate a professional HR report.

        Candidate:
        {profile}

        Score:
        {score}

        Decision:
        {decision}

        Keep it concise.
        """

        return self.llm.run(prompt)