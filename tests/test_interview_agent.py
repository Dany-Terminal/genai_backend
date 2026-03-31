# tests/test_interview_agent.py

from agents.interview_agent import InterviewAgent
from services.llm_service import llm

def test_interview_agent():
    agent = InterviewAgent(llm)

    result = agent.run(
        {"skills": ["python", "ml"]},
        "Looking for ML engineer"
    )

    print("\nInterview Questions:", result)

    assert isinstance(result, list)