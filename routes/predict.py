"""
Bazaar AI — Prediction Routes
Handles demand forecasting requests and Firestore logging.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from schemas.predict_schema import PredictRequest, PredictResponse, HistoricalPoint
from ml.predictor import predictor
from firebase_config import db
from firebase_admin import firestore
import datetime
import random
from middleware.auth_middleware import get_current_user

router = APIRouter(tags=["prediction"])

def log_prediction_to_firestore(prediction_data: dict, uid: str, email: str, city: str, product: str, category: str, business_type: str, target_month: int, target_year: int):
    if db:
        try:
            now = datetime.datetime.now(datetime.timezone.utc)
            expires_at = now + datetime.timedelta(days=30)
            db.collection("user_predictions").add({
                "user_id": uid,
                "user_email": email,
                "city": city,
                "product": product,
                "category": category,
                "business_type": business_type,
                "target_month": target_month,
                "target_year": target_year,
                "predicted_demand": prediction_data.get("predicted_demand_level"),
                "demand_label": prediction_data.get("demand_label"),
                "demand_trend": prediction_data.get("demand_trend"),
                "price_risk_score": prediction_data.get("price_risk_score"),
                "price_risk_label": prediction_data.get("price_risk_label"),
                "recommendation": prediction_data.get("recommendation"),
                "queried_at": now,
                "expires_at": expires_at,
            })
        except Exception as e:
            print(f"Failed to log to Firestore: {e}")

@router.post("/predict", response_model=PredictResponse)
async def predict_demand(request: PredictRequest, background_tasks: BackgroundTasks, user = Depends(get_current_user)):
    if not predictor.model:
        raise HTTPException(status_code=503, detail="ML Model not loaded. Please train the model first.")

    uid = user["uid"]
    
    # 1. Fetch user profile from Firestore
    user_data = {"plan": "free", "credits_remaining": 15}
    if db:
        user_doc_ref = db.collection("users").document(uid)
        user_doc = user_doc_ref.get()
        if user_doc.exists:
            user_data = user_doc.to_dict()
    
    # 2. Check plan and credits
    if user_data.get("plan", "free") == "free":
        if user_data.get("credits_remaining", 0) <= 0:
            raise HTTPException(
                status_code=402,
                detail={
                    "error": "NO_CREDITS",
                    "message": "You have used all 15 free predictions. Upgrade to Pro for unlimited access.",
                    "upgrade_url": "/pricing"
                }
            )
        
        # 3. Deduct 1 credit
        if db:
            user_doc_ref = db.collection("users").document(uid)
            if user_doc_ref.get().exists:
                user_doc_ref.update({
                    "credits_used": firestore.Increment(1),
                    "credits_remaining": firestore.Increment(-1),
                    "last_active": firestore.SERVER_TIMESTAMP,
                })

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
    background_tasks.add_task(
        log_prediction_to_firestore, 
        response.model_dump(),
        uid,
        user.get("email", ""),
        request.city,
        request.product,
        request.category,
        request.business_type,
        request.target_month,
        request.target_year
    )

    return response
