from fastapi import FastAPI
from routers.recommendation_controller import router as recommendation_router

app = FastAPI(title="LangChain Learning API", version="1.0.0")

app.include_router(recommendation_router)
