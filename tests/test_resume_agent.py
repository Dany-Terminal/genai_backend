from agents.resume_agent import ResumeAgent
from services.llm_service import llm

agent = ResumeAgent(llm)

result = agent.run("data/resumes/test.pdf")

print("\nRESULT:\n", result)