from pydantic import BaseModel, Field


class RestaurantNameRequest(BaseModel):
    cuisine: str = Field(..., min_length=2, examples=["Indian"])
    style: str = Field(default="fancy", examples=["modern", "royal"])


class RestaurantNameResponse(BaseModel):
    cuisine: str
    style: str
    name: str
