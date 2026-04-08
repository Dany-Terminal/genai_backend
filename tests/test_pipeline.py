from agents.resume_agent import ResumeAgent
from agents.skill_agent import SkillAgent
from agents.interview_agent import InterviewAgent
from agents.decision_agent import DecisionAgent
from agents.report_agent import ReportAgent

from services.llm_service import llm


def test_pipeline():

    # ----------------------------
    # Step 1: Resume Agent
    # ----------------------------
    resume_agent = ResumeAgent(llm)

    profile = resume_agent.run("data/resumes/test.pdf")

    print("\n✅ Resume Output:\n", profile)


    # ----------------------------
    # Step 2: Skill Agent
    # ----------------------------
    skill_agent = SkillAgent()

    job_skills = ["python", "machine learning", "docker"]

    skill_result = skill_agent.run(
        profile["skills"],
        job_skills
    )

    print("\n✅ Skill Output:\n", skill_result)


    # ----------------------------
    # Step 3: Interview Agent
    # ----------------------------
    interview_agent = InterviewAgent(llm)

    questions = interview_agent.run(
        profile,
        job_skills
    )

    print("\n✅ Interview Questions:\n", questions)


    # ----------------------------
    # Step 4: Decision Agent
    # ----------------------------
    decision_agent = DecisionAgent()

    decision = decision_agent.run(
        skill_result["match_score"]
    )

    print("\n✅ Decision:\n", decision)


    # ----------------------------
    # Step 5: Report Agent
    # ----------------------------
    report_agent = ReportAgent(llm)

    report = report_agent.run(
        profile,
        skill_result["match_score"],
        decision
    )

    print("\n✅ Final Report:\n", report)


if __name__ == "__main__":
    test_pipeline()