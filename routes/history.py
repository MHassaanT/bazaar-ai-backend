"""
Bazaar AI — History Routes
Retrieves historical prediction logs or dataset trends.
"""

from fastapi import APIRouter
from schemas.data_schema import HistoryPoint
from ml.loader import get_dataset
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
