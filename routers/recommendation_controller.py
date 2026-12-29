from fastapi import APIRouter, Depends, HTTPException
from repositories.llm_repository import LLMRepository
from schemas.recommendation import RestaurantNameRequest, RestaurantNameResponse
from services.recommendation_service import RecommendationService
from services.gemini_llm import suggest_cat_name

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

