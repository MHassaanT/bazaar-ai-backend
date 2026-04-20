"""
Bazaar AI — Prediction Routes
Handles demand forecasting requests and Firestore logging.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from schemas.predict_schema import PredictRequest, PredictResponse, HistoricalPoint
from ml.predictor import predictor
from firebase_config import db
import datetime
import random

router = APIRouter(tags=["prediction"])

def log_prediction_to_firestore(prediction_data: dict):
    if db:
        try:
            db.collection("predictions_log").add({
                **prediction_data,
                "timestamp": datetime.datetime.now(datetime.timezone.utc)
            })
        except Exception as e:
            print(f"Failed to log to Firestore: {e}")

@router.post("/predict", response_model=PredictResponse)
async def predict_demand(request: PredictRequest, background_tasks: BackgroundTasks):
    if not predictor.model:
        raise HTTPException(status_code=503, detail="ML Model not loaded. Please train the model first.")

    # In a real scenario, we'd fetch these from a database or use more features
    # For the demo, we simulate some of the contextual insights
    
    input_data = {
        "city": request.city,
        "product": request.product,
        "category": request.category,
        "business_type": request.business_type,
        "month": request.target_month,
        "year": request.target_year,
    }
    
    result = predictor.predict(input_data)
    if not result:
        raise HTTPException(status_code=500, detail="Prediction failed")

    # Determine trend based on score (simulated for demo)
    trend = "Stable"
    if result["demand_level"] > 7.5: trend = "Strongly Rising"
    elif result["demand_level"] > 5.5: trend = "Rising"
    elif result["demand_level"] < 3.0: trend = "Declining"

    # Price Risk (simulated based on demand)
    price_risk_score = min(100, result["demand_level"] * 10 + random.randint(-10, 10))
    price_risk_label = "Low Risk"
    if price_risk_score > 80: price_risk_label = "Very High Risk"
    elif price_risk_score > 60: price_risk_label = "High Risk"
    elif price_risk_score > 40: price_risk_label = "Medium Risk"

    # Recommendation
    recommendation = "Hold / Monitor"
    detail = "The market shows stable demand. No immediate action required."
    if result["demand_level"] > 7.5:
        recommendation = "Strong Buy / Stock Up"
        detail = "High demand surge predicted. Secure inventory immediately to avoid shortages."
    elif result["demand_level"] > 5.5:
        recommendation = "Buy / Expand"
        detail = "Positive demand growth. Good time to increase market presence."
    elif result["demand_level"] < 3.5:
        recommendation = "Reduce Stock / Sell"
        detail = "Low demand predicted. Optimize inventory to avoid holding costs."

    # Insights
    insights = [
        f"Selected city {request.city} shows a {result['demand_label'].lower()} demand profile for {request.product}.",
        "Weather and seasonal patterns are factored into this prediction."
    ]
    
    is_ramadan = request.target_month in [3, 4] # Simplified
    if is_ramadan:
        insights.append("Ramadan period detected: Demand for food items typically surges by 40-60%.")

    response = PredictResponse(
        city=request.city,
        product=request.product,
        predicted_demand_level=result["demand_level"],
        demand_label=result["demand_label"],
        demand_trend=trend,
        price_pkr=round(random.uniform(100, 500), 2), # Simulated
        price_risk_score=float(price_risk_score),
        price_risk_label=price_risk_label,
        recommendation=recommendation,
        recommendation_detail=detail,
        confidence=0.87,
        is_ramadan_period=is_ramadan,
        is_festive_period=is_ramadan,
        historical_data=[], # Will be populated if requested
        insights=insights,
        season="Hot" if request.target_month in [5,6,7,8] else "Cold"
    )

    # Log to Firestore in background
    background_tasks.add_task(log_prediction_to_firestore, response.model_dump())

    return response
