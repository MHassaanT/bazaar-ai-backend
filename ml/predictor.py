"""
Bazaar AI — Prediction Module
Loads trained models and provides inference functions.
"""

import os
import joblib
import pandas as pd
import numpy as np
from ml.preprocessor import Preprocessor

MODELS_DIR = "models/"

class Predictor:
    def __init__(self):
        self.model = None
        self.preprocessor = None
        self.load_model()

    def load_model(self):
        model_path = os.path.join(MODELS_DIR, 'random_forest_model.pkl')
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
            self.preprocessor = Preprocessor.load(MODELS_DIR)
            print("📦 ML Model and Preprocessor loaded successfully.")
        else:
            print("⚠️ Warning: Model artifacts not found. Please run train_model.py.")

    def predict(self, input_data: dict):
        if not self.model:
            return None

        # Prepare input dataframe
        # We need to match the feature columns used during training
        df_input = pd.DataFrame([input_data])
        
        # Fill missing columns with defaults if necessary
        for col in self.preprocessor.feature_columns:
            if col not in df_input.columns:
                df_input[col] = 0 # Default for numerical or handle appropriately
        
        # Transform
        X = self.preprocessor.transform(df_input)
        
        # Predict
        prediction = self.model.predict(X)[0]
        
        # Derived values
        demand_label = self.get_demand_label(prediction)
        
        return {
            "demand_level": round(float(prediction), 2),
            "demand_label": demand_label
        }

    @staticmethod
    def get_demand_label(score):
        if score >= 8.5: return "Extreme"
        if score >= 7.0: return "Very High"
        if score >= 5.5: return "High"
        if score >= 4.0: return "Medium"
        if score >= 2.5: return "Low"
        return "Very Low"

predictor = Predictor()
