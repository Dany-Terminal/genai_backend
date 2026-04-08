# app/agents/skill_agent.py

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from schemas.agent_schema import SkillMatchSchema


class SkillAgent:

    def __init__(self):
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def run(self, candidate_skills, job_skills):

        candidate_text = " ".join(candidate_skills)
        job_text = " ".join(job_skills)

        emb1 = self.model.encode([candidate_text])
        emb2 = self.model.encode([job_text])

        score = cosine_similarity(emb1, emb2)[0][0]

        missing = list(set(job_skills) - set(candidate_skills))

        return SkillMatchSchema(
            match_score=float(score),
            missing_skills=missing
        ).dict()