"""
Bazaar AI — Data Preprocessing Module
Handles feature encoding and scaling for the market demand dataset.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import os

CATEGORICAL_FEATURES = [
    'city', 'product', 'category', 'business_type', 'month_name', 
    'province', 'season', 'weather', 'demand_label', 'price_risk_label',
    'recommendation'
]

NUMERICAL_FEATURES = [
    'year', 'month', 'city_population_m', 'annual_inflation_rate', 
    'cost_index', 'price_volatility', 'is_ramadan', 'is_eid_ul_fitr', 
    'is_eid_ul_adha', 'is_festive', 'is_winter', 'is_summer', 'is_monsoon'
]

class Preprocessor:
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.feature_columns = []

    def fit(self, df):
        # Convert necessary columns
        df = df.copy()
        
        # Initialize label encoders
        for col in CATEGORICAL_FEATURES:
            if col in df.columns:
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
        
        # Prep features for scaling
        all_features = [c for c in df.columns if c in CATEGORICAL_FEATURES + NUMERICAL_FEATURES]
        self.feature_columns = all_features
        
        # Fit scaler
        self.scaler.fit(df[self.feature_columns])
        
    def transform(self, df):
        df = df.copy()
        for col, le in self.label_encoders.items():
            if col in df.columns:
                # Handle unknown labels by mapping them to the first known label or mode
                known_classes = set(le.classes_)
                df[col] = df[col].apply(lambda x: x if x in known_classes else le.classes_[0])
                df[col] = le.transform(df[col].astype(str))
        
        return self.scaler.transform(df[self.feature_columns])

    def save(self, directory):
        os.makedirs(directory, exist_ok=True)
        joblib.dump(self.label_encoders, os.path.join(directory, 'label_encoders.pkl'))
        joblib.dump(self.scaler, os.path.join(directory, 'scaler.pkl'))
        joblib.dump(self.feature_columns, os.path.join(directory, 'feature_columns.pkl'))

    @classmethod
    def load(cls, directory):
        instance = cls()
        instance.label_encoders = joblib.load(os.path.join(directory, 'label_encoders.pkl'))
        instance.scaler = joblib.load(os.path.join(directory, 'scaler.pkl'))
        instance.feature_columns = joblib.load(os.path.join(directory, 'feature_columns.pkl'))
        return instance
