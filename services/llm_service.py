# services/llm_service.py
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Use YOUR existing variable names
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables")

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)


class GeminiLLM:
    """Modern Gemini wrapper using google-generativeai SDK"""

    def __init__(self, model_name: str = GEMINI_MODEL):
        self.model = genai.GenerativeModel(model_name)

    def run(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)

            if not response.text:
                raise ValueError("Empty response from Gemini")

            return response.text

        except Exception as e:
            print("LLM API error:", e)
            raise


# Singleton instance
llm = GeminiLLM()
