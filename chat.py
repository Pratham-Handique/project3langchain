import os
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from secret_key import google_api_key

os.environ["GOOGLE_API_KEY"] = google_api_key

app = FastAPI()
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


class PromptRequest(BaseModel):
    prompt: str
@app.post("/generate")
def generate(req: PromptRequest):
    response = llm.invoke(req.prompt)
    return {"reply": response.text}