from fastapi import APIRouter, Depends, HTTPException
from schemas.predict_schema import BestCitiesRequest, BestProductsRequest
from middleware.auth_middleware import get_current_user
from firebase_config import db
from ml.predictor import predictor

router = APIRouter(tags=["recommend"])

def check_pro_access(uid: str):
    user_doc = db.collection("users").document(uid).get()
    if not user_doc.exists:
        raise HTTPException(status_code=404, detail="User profile not found")
    user_data = user_doc.to_dict()
    if user_data.get("plan") != "pro":
        raise HTTPException(
            status_code=403, 
            detail="This feature requires Bazaar AI Pro"
        )
    return user_data

@router.post("/recommend/best-cities")
async def recommend_best_cities(request: BestCitiesRequest, user = Depends(get_current_user)):
    check_pro_access(user["uid"])
    
    cities = ["Karachi", "Lahore", "Faisalabad", "Rawalpindi", "Islamabad",
              "Multan", "Peshawar", "Quetta", "Hyderabad", "Gujranwala",
              "Sialkot", "Bahawalpur"]
    
    results = []
    for city in cities:
        prediction = predictor.predict({
            "city": city,
            "product": request.product,
            "category": request.category,
            "business_type": request.business_type,
            "target_month": request.target_month,
            "target_year": request.target_year,
            "month": request.target_month,
            "year": request.target_year
        })
        if not prediction:
            continue
        score = prediction["demand_level"] * 10 - prediction["price_risk_score"] * 0.2
        results.append({
            "city": city,
            "rank": 0,
            "predicted_demand_level": prediction["demand_level"],
            "demand_label": prediction["demand_label"],
            "demand_trend": "Stable",  # Placeholder
            "price_risk_score": prediction["price_risk_score"],
            "price_risk_label": prediction.get("price_risk_label", "Medium Risk"),
            "recommendation": prediction.get("recommendation", "Hold / Monitor"),
            "score": score
        })
    
    results.sort(key=lambda x: x["score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1
    
    return {"product": request.product, "recommendations": results}

@router.post("/recommend/best-products")
async def recommend_best_products(request: BestProductsRequest, user = Depends(get_current_user)):
    check_pro_access(user["uid"])
    
    combos = [
        ("Sugar", "Staple Foods", "Grocery Store"),
        ("Wheat Flour (Atta)", "Staple Foods", "Grocery Store"),
        ("Broiler Chicken", "Protein & Meat", "Butcher Shop"),
        ("Fresh Milk", "Dairy", "Dairy Shop"),
        ("Desi Ghee", "Dairy", "Grocery Store"),
        ("Cooking Oil (Sunflower)", "Cooking Essentials", "Grocery Store"),
        ("Onions", "Fresh Produce", "Vegetable Market"),
        ("Lipton Tea", "Beverages", "Kiryana Store"),
        ("Paracetamol", "Healthcare", "Pharmacy / Medical"),
        ("Cotton Fabric", "Clothing", "Clothing Store"),
        ("Women Lawn Suit", "Clothing", "Clothing Store"),
        ("LPG Cylinder (11kg)", "Fuel & Energy", "Fuel Shop"),
        ("Daal Mash", "Pulses", "Grocery Store"),
        ("Eggs", "Protein & Meat", "General Store"),
    ]
    
    results = []
    for product, category, biz_type in combos:
        prediction = predictor.predict({
            "city": request.city,
            "product": product,
            "category": category,
            "business_type": biz_type,
            "target_month": request.target_month,
            "target_year": request.target_year,
            "month": request.target_month,
            "year": request.target_year
        })
        if not prediction:
            continue
        
        score = prediction["demand_level"] * 10 - prediction["price_risk_score"] * 0.2
        results.append({
            "product": product,
            "category": category,
            "business_type": biz_type,
            "predicted_demand_level": prediction["demand_level"],
            "demand_label": prediction["demand_label"],
            "demand_trend": "Stable",
            "price_risk_score": prediction["price_risk_score"],
            "price_risk_label": prediction.get("price_risk_label", "Medium Risk"),
            "recommendation": prediction.get("recommendation", "Hold / Monitor"),
            "opportunity_score": round(score, 1),
        })
    
    results.sort(key=lambda x: x["opportunity_score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1
    
    return {
        "city": request.city,
        "top_recommendations": results[:10],
        "best_opportunity": results[0] if results else None,
    }
