from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    max_tokens=None,
    timeout=None,
    max_retries=2,
)
def suggest_cat_name() -> str:
    response = model.invoke("Suggest one name for my cat.")
    return response.text.strip()

def translate(messages) :
    ai_msg = model.invoke(messages)
    response=ai_msg.content[0]["text"]
    return response

def promptTemplate():
    response = PromptTemplate(
        input_variables=["animal"],
        template="what is the difference between chimpanjee and a {animal}"
    ).format(animal="monkey")
    return response

