"""Bazaar AI — Pydantic schemas for prediction request/response."""

from __future__ import annotations

from pydantic import BaseModel, Field, field_validator


class HistoricalPoint(BaseModel):
    year: int
    month: int
    demand_level: float
    price_pkr: float


class PredictRequest(BaseModel):
    city: str = Field(..., min_length=1, description="Pakistani city name")
    product: str = Field(..., min_length=1, description="Product name")
    category: str = Field(..., min_length=1, description="Product category")
    business_type: str = Field(..., min_length=1, description="Type of business")
    target_month: int = Field(..., ge=1, le=12, description="Target month (1-12)")
    target_year: int = Field(..., ge=2024, le=2030, description="Target year")
    include_historical: bool = Field(True, description="Include historical chart data")

    @field_validator("city")
    @classmethod
    def validate_city(cls, v: str) -> str:
        valid_cities = {
            "Bahawalpur", "Faisalabad", "Gujranwala", "Hyderabad",
            "Islamabad", "Karachi", "Lahore", "Multan",
            "Peshawar", "Quetta", "Rawalpindi", "Sialkot",
        }
        if v not in valid_cities:
            raise ValueError(f"City '{v}' is not in our dataset. Valid cities: {sorted(valid_cities)}")
        return v

    @field_validator("target_year")
    @classmethod
    def validate_year(cls, v: int) -> int:
        if v < 2024 or v > 2030:
            raise ValueError("Year must be between 2024 and 2030.")
        return v


class PredictResponse(BaseModel):
    city: str
    product: str
    predicted_demand_level: float
    demand_label: str
    demand_trend: str
    price_pkr: float
    price_risk_score: float
    price_risk_label: str
    recommendation: str
    recommendation_detail: str
    confidence: float
    is_ramadan_period: bool
    is_festive_period: bool
    historical_data: list[HistoricalPoint]
    insights: list[str]
    model_used: str = "Random Forest Regressor"
    season: str


class PredictErrorResponse(BaseModel):
    error: str
    detail: str

class BestCitiesRequest(BaseModel):
    product: str
    category: str
    business_type: str
    target_month: int = Field(..., ge=1, le=12)
    target_year: int = Field(..., ge=2024, le=2030)

class BestProductsRequest(BaseModel):
    city: str
    target_month: int = Field(..., ge=1, le=12)
    target_year: int = Field(..., ge=2024, le=2030)
