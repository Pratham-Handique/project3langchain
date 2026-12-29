from fastapi import FastAPI
from routers.recommendation_router import router as recommendation_router
from routers.test_router import router as test_router

app = FastAPI(title="LangChain Learning API", version="1.0.0")

app.include_router(recommendation_router)
app.include_router(test_router)