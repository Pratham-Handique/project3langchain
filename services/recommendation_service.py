from repositories.llm_repository import LLMRepository
from schemas.recommendation import RestaurantNameRequest, RestaurantNameResponse


class RecommendationService:
    """Business logic layer — builds prompts and shapes the response."""

    def __init__(self, llm_repo: LLMRepository):
        self.llm_repo = llm_repo

    def suggest_restaurant_name(
        self, request: RestaurantNameRequest
    ) -> RestaurantNameResponse:
        prompt = (
            f"I want to open a {request.style} restaurant for {request.cuisine} food. "
            "Suggest one name only, with no explanation."
        )
        name = self.llm_repo.generate(prompt)
        return RestaurantNameResponse(
            cuisine=request.cuisine,
            style=request.style,
            name=name,
        )


    def getRecommendation(self)->str:
        return "hey there"

