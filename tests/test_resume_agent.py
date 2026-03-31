# tests/test_resume_agent.py

from agents.resume_agent import ResumeAgent
from services.llm_service import llm

def test_resume_agent():
    agent = ResumeAgent(llm)

    result = agent.run("data/resumes/test.pdf")

    print("\nResume Output:", result)

    assert "skills" in result
    assert isinstance(result["skills"], list)