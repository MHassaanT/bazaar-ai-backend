"""
Bazaar AI — Data Loader Utility
Centralized loading and caching of market datasets.
"""

import os
import pandas as pd

# Cache for dataset to avoid repeated file I/O
_DATASET_CACHE = None

def get_dataset():
    """Helper to load and cache the dataset."""
    global _DATASET_CACHE
    if _DATASET_CACHE is None:
        # Path relative to the backend root
        data_path = "data/pakistan_market_demand_dataset.csv"
        if not os.path.exists(data_path):
            # Fallback for different CWDs if needed
            alt_path = os.path.join(os.path.dirname(__file__), "..", "data", "pakistan_market_demand_dataset.csv")
            if os.path.exists(alt_path):
                data_path = alt_path
            else:
                print(f"⚠️ Error: Dataset not found at {data_path}")
                return None
        
        try:
            print(f"📊 Loading dataset into memory from {data_path}...")
            _DATASET_CACHE = pd.read_csv(data_path)
            print("✅ Dataset loaded successfully.")
        except Exception as e:
            print(f"❌ Failed to load dataset: {e}")
            return None
            
    return _DATASET_CACHE
