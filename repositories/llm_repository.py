import os
from langchain_google_genai import ChatGoogleGenerativeAI
from secret_key import google_api_key

os.environ["GOOGLE_API_KEY"] = google_api_key


class LLMRepository:
    """Handles direct communication with the Gemini LLM (external dependency)."""

    def __init__(self, model: str = "gemini-3.5-flash-lite"):
        self.llm = ChatGoogleGenerativeAI(model=model)

    def generate(self, prompt: str) -> str:
        response = self.llm.invoke(prompt)
        return response.text.strip()
