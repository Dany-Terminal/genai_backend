from agents.skill_agent import SkillAgent
from agents.interview_agent import InterviewAgent

skill_agent = SkillAgent()
interview_agent = InterviewAgent(llm)

profile = result

score = skill_agent.run(profile["skills"], ["python", "ml"])
questions = interview_agent.run(profile, ["python", "ml"])

print(score)
print(questions)