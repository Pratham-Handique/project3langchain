from fastapi import APIRouter, Depends, HTTPException
from repositories.llm_repository import LLMRepository
from schemas.recommendation import RestaurantNameRequest, RestaurantNameResponse
from services import gemini_llm
from services.recommendation_service import RecommendationService
from services.gemini_llm import *

router = APIRouter(prefix="/api/v1/recommendations", tags=["Recommendations"])


# Dependency injection (similar to Spring's @Autowired)
def get_recommendation_service():
    return RecommendationService(llm_repo=LLMRepository())


@router.post("/restaurant-name", response_model=RestaurantNameResponse)
def suggest_restaurant_name(request,service):
    try:
        return service.suggest_restaurant_name(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.get("/getrecommendation")
def getrecommendation():
    recommendation = RecommendationService(llm_repo=None)
    res = recommendation.getRecommendation()
    return res


@router.get("/cat-name")
def get_cat_name():
    return {"name": suggest_cat_name()}

@router.get("/translate")
def getTranslate():
    messages = [
        (
            "system",
            "You are a helpful assistant that translates English to French. Translate the user sentence.",
        ),
        ("human", "I love programming."),
    ]
    return translate(messages)

@router.post("/translate")
def translate(userinput:dict[str,str]):
    messages = [
        (
            "system",
            "You are a helpful assistant that translates English to French. Translate the user sentence.",
        ),
        ("human",userinput["userinput"]),
    ]
    return gemini_llm.translate(messages)

@router.get("/getPrompt")
def getPrompt():
    return gemini_llm.promptTemplate()

