"""
Bazaar AI — ML Training Script
Trains Regressor models for demand and price prediction.
"""

import pandas as pd
import numpy as np
import os
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from preprocessor import Preprocessor

DATA_PATH = "data/pakistan_market_demand_dataset.csv"
MODELS_DIR = "models/"

def train():
    print("🚀 Starting Bazaar AI Model Training...")
    
    if not os.path.exists(DATA_PATH):
        print(f"❌ Error: Dataset not found at {DATA_PATH}")
        return

    # Load data
    df = pd.read_csv(DATA_PATH)
    print(f"📊 Loaded {len(df)} rows of data.")

    # Targets
    y_demand = df['demand_level']
    y_price = df['price_pkr']
    y_risk = df['price_risk_score']

    # Initialize and fit preprocessor
    # We exclude the target columns from the feature set
    feature_candidates = df.drop(['demand_level', 'price_pkr', 'price_risk_score', 'date', 'month_name', 'price_risk_label', 'demand_label', 'recommendation', 'demand_trend', 'shortage_risk', 'latitude', 'longitude'], axis=1)
    
    preprocessor = Preprocessor()
    preprocessor.fit(feature_candidates)
    X = preprocessor.transform(feature_candidates)
    
    print(f"🛠️ Preprocessing complete. Features: {len(preprocessor.feature_columns)}")

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y_demand, test_size=0.2, random_state=42)

    # Train Random Forest
    print("🧠 Training Random Forest Regressor for Demand Level...")
    model = RandomForestRegressor(n_estimators=50, max_depth=15, n_jobs=-1, random_state=42)
    model.fit(X_train, y_train)

    # Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"📈 Demand Forecast Accuracy (R²): {r2:.4f}")
    print(f"📉 Demand Forecast MAE: {mae:.4f}")

    # Save artifacts
    print(f"💾 Saving components to {MODELS_DIR}...")
    os.makedirs(MODELS_DIR, exist_ok=True)
    joblib.dump(model, os.path.join(MODELS_DIR, 'random_forest_model.pkl'))
    preprocessor.save(MODELS_DIR)

    print("✅ Training complete. Bazaar AI is ready for inference.")

if __name__ == "__main__":
    train()
