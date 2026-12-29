import os
from langchain_google_genai import ChatGoogleGenerativeAI
from secret_key import google_api_key
os.environ["GOOGLE_API_KEY"] = google_api_key

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_tokens=None,
    timeout=None,
    max_retries=2,
)


def suggest_cat_name() -> str:
    response = model.invoke("Suggest one name for my cat.")
    return response.text.strip()