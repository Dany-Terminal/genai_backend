# services/llm_service.py

import requests


class OllamaLLM:
    def __init__(self, model="llama3"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def run(self, prompt: str) -> str:
        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": f"""
                    You are a strict JSON generator.
                    Always return valid JSON only.

                    {prompt}
                    """,
                    "stream": False
                }
            )

            result = response.json()
            return result.get("response", "")

        except Exception as e:
            print("Ollama error:", e)
            return ""


# Replace this line 👇
llm = OllamaLLM()