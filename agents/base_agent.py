import json
import logging

logger = logging.getLogger(__name__)


class BaseAgent:

    def __init__(self, llm):
        self.llm = llm

    def safe_llm_call(self, prompt: str):
        try:
            response = self.llm.run(prompt)
            return response
        except Exception as e:
            logger.error(f"LLM Error: {e}")
            return None

    def parse_json(self, text: str):
        try:
            return json.loads(text)
        except:
            return {}