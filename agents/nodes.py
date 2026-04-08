# app/agents/nodes.py

from agents.resume_agent import ResumeAgent
from agents.skill_agent import SkillAgent
from agents.interview_agent import InterviewAgent
from agents.decision_agent import DecisionAgent
from agents.report_agent import ReportAgent
from services.llm_service import llm

resume_agent = ResumeAgent(llm)
skill_agent = SkillAgent()
interview_agent = InterviewAgent(llm)
decision_agent = DecisionAgent()
report_agent = ReportAgent(llm)


def resume_node(state):
    return {"profile": resume_agent.run(state["resume_path"])}


def skill_node(state):
    return {
        "score": skill_agent.run(
            state["profile"]["skills"],
            state["job_desc"]
        )
    }


def interview_node(state):
    return {
        "questions": interview_agent.run(
            state["profile"],
            state["job_desc"]
        )
    }


def decision_node(state):
    result = decision_agent.run(state["score"]["match_score"])
    return {"decision": result}


def report_node(state):
    report = report_agent.run(
        state["profile"],
        state["score"]["match_score"],
        state["decision"]
    )
    return {"report": report}