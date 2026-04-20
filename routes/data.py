"""
Bazaar AI — Data Routes
Provides endpoints for cities, products, and categories.
"""

from fastapi import APIRouter, HTTPException
from schemas.data_schema import City, Product, ProductGroup, BusinessType, HeatmapData, HeatmapCell
import pandas as pd
import os

router = APIRouter(tags=["data"])

# Static metadata based on dataset analysis
CITIES = [
    City(name="Karachi", province="Sindh", population_m=16.1, lat=24.8607, lon=67.0011),
    City(name="Lahore", province="Punjab", population_m=13.1, lat=31.5204, lon=74.3587),
    City(name="Faisalabad", province="Punjab", population_m=3.6, lat=31.4504, lon=73.1350),
    City(name="Rawalpindi", province="Punjab", population_m=2.3, lat=33.6007, lon=73.0679),
    City(name="Gujranwala", province="Punjab", population_m=2.3, lat=32.1877, lon=74.1945),
    City(name="Peshawar", province="KPK", population_m=2.0, lat=33.9973, lon=71.4774),
    City(name="Multan", province="Punjab", population_m=1.9, lat=30.1575, lon=71.5249),
    City(name="Hyderabad", province="Sindh", population_m=1.7, lat=25.3960, lon=68.3578),
    City(name="Quetta", province="Balochistan", population_m=1.2, lat=30.1798, lon=66.9750),
    City(name="Islamabad", province="Federal", population_m=1.1, lat=33.6844, lon=73.0479),
    City(name="Bahawalpur", province="Punjab", population_m=0.8, lat=29.3544, lon=71.6911),
    City(name="Sialkot", province="Punjab", population_m=0.7, lat=32.4945, lon=74.5229),
]

BUSINESS_TYPES = [
    BusinessType(name="General Store", icon="Store"),
    BusinessType(name="Supermarket", icon="ShoppingCart"),
    BusinessType(name="Wholesale Market", icon="Warehouse"),
    BusinessType(name="Kiryana Store", icon="Box"),
    BusinessType(name="Grocery Store", icon="Apple"),
    BusinessType(name="Dairy Shop", icon="Milk"),
    BusinessType(name="Vegetable Market", icon="Sprout"),
    BusinessType(name="Pharmacy / Medical", icon="Pill"),
    BusinessType(name="Bakery / Confectionery", icon="Cake"),
]

@router.get("/cities", response_model=list[City])
async def get_cities():
    return CITIES

@router.get("/business-types", response_model=list[BusinessType])
async def get_business_types():
    return BUSINESS_TYPES

@router.get("/products", response_model=list[ProductGroup])
async def get_products():
    # In a real app, we'd load this from a DB or Config
    # Grouping products by category for the UI
    data_path = "data/pakistan_market_demand_dataset.csv"
    if not os.path.exists(data_path):
        return []
    
    df = pd.read_csv(data_path)
    groups = []
    for cat in sorted(df['category'].unique()):
        prods = df[df['category'] == cat][['product', 'unit']].drop_duplicates()
        products_list = [
            Product(name=p['product'], category=cat, unit=p['unit']) 
            for _, p in prods.iterrows()
        ]
        groups.append(ProductGroup(category=cat, products=products_list))
    
    return groups

@router.get("/explore/heatmap", response_model=HeatmapData)
async def get_heatmap_data(city: str = None, product: str = None):
    data_path = "data/pakistan_market_demand_dataset.csv"
    if not os.path.exists(data_path):
        raise HTTPException(status_code=503, detail="Dataset not found")
        
    df = pd.read_csv(data_path)
    
    # Calculate average demand per city/product for the latest year in dataset
    latest_year = df['year'].max()
    filtered_df = df[df['year'] == latest_year]
    
    if city:
        filtered_df = filtered_df[filtered_df['city'] == city]
    if product:
        filtered_df = filtered_df[filtered_df['product'] == product]
        
    heatmap_df = filtered_df.groupby(['city', 'product'])['demand_level'].mean().reset_index()
    
    cities = sorted(filtered_df['city'].unique())
    products = sorted(filtered_df['product'].unique())[:15] # Limit for UI performance
    
    cells = []
    for _, row in heatmap_df.iterrows():
        if row['product'] in products:
            label = "Medium" # Default fallback
            score = row['demand_level']
            if score >= 8.5: label = "Extreme"
            elif score >= 7.0: label = "Very High"
            elif score >= 5.5: label = "High"
            elif score >= 4.0: label = "Medium"
            elif score >= 2.5: label = "Low"
            else: label = "Very Low"
                
            cells.append(HeatmapCell(
                city=row['city'],
                product=row['product'],
                demand_level=round(row['demand_level'], 2),
                demand_label=label
            ))
            
    return HeatmapData(cities=cities, products=products, data=cells)
