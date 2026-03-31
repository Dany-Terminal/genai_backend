from pydantic import BaseSettings

class Settings(BaseSettings):
    mongo_uri: str = "mongodb://localhost:27017"
    llm_model: str = "gemini-1.5-flash"

settings = Settings()