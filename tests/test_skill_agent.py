# tests/test_skill_agent.py

from agents.skill_agent import SkillAgent

def test_skill_agent():
    agent = SkillAgent()

    result = agent.run(
        ["python", "machine learning"],
        ["python", "docker", "ml"]
    )

    print("\nSkill Output:", result)

    assert "match_score" in result
    assert 0 <= result["match_score"] <= 1