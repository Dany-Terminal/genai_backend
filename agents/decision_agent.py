# app/agents/decision_agent.py

class DecisionAgent:

    def run(self, score: float):

        if score > 0.75:
            return {
                "decision": "Shortlist",
                "confidence": "High"
            }

        elif score > 0.5:
            return {
                "decision": "Hold",
                "confidence": "Medium"
            }

        else:
            return {
                "decision": "Reject",
                "confidence": "Low"
            }