"""
Bazaar AI — History Routes
Retrieves historical prediction logs or dataset trends.
"""

from fastapi import APIRouter, Depends, HTTPException
from schemas.data_schema import HistoryPoint
from ml.loader import get_dataset
from firebase_config import db
from middleware.auth_middleware import get_current_user
from datetime import datetime, timedelta
import os

router = APIRouter(tags=["history"])

@router.get("/history/{city}/{product}", response_model=list[HistoryPoint])
async def get_history(city: str, product: str):
    df = get_dataset()
    if df is None:
        return []
    
    # Filter for city and product
    history_df = df[(df['city'] == city) & (df['product'] == product)]
    
    # Get last 12 months in dataset for variety
    history_df = history_df.sort_values(['year', 'month']).tail(12)
    
    points = [
        HistoryPoint(
            year=row['year'],
            month=row['month'],
            demand_level=round(row['demand_level'], 2),
            price_pkr=round(row['price_pkr'], 2),
            demand_label=row['demand_label']
        )
        for _, row in history_df.iterrows()
    ]
    
    return points

@router.get("/history/my")
async def get_my_history(limit: int = 20, user = Depends(get_current_user)):
    uid = user["uid"]
    
    if db is None:
        return []

    now = datetime.utcnow()
    thirty_days_ago = now - timedelta(days=30)
    
    docs = (
        db.collection("user_predictions")
        .where("user_id", "==", uid)
        .stream()
    )
    
    results = []
    for doc in docs:
        d = doc.to_dict()
        d["id"] = doc.id
        results.append(d)
        
    # Sort in python to bypass Firestore composite index requirement
    results.sort(key=lambda x: x.get("queried_at", ""), reverse=True)
    return results[:limit]

@router.delete("/history/{prediction_id}")
async def delete_history_item(prediction_id: str, user = Depends(get_current_user)):
    if db is None:
        return {"status": "ok"}

    uid = user["uid"]
    doc_ref = db.collection("user_predictions").document(prediction_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Prediction not found")
        
    if doc.to_dict().get("user_id") != uid:
        raise HTTPException(status_code=403, detail="Not authorized to delete this record")
        
    doc_ref.delete()
    return {"status": "ok"}
