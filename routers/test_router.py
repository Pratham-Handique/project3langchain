from fastapi import APIRouter

from routers.recommendation_router import router
from services import prompt_generator


router=APIRouter()
@router.get("/getPrompt")
def getPrompt():
    return prompt_generator.testPromptTemplate()