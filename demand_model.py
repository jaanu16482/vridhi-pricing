
"""
demand_model.py

Uses REAL dataset for training instead of synthetic data.
Predicts sales based on:
- price
- marketing_spend
- external_factor
- category (encoded)
"""

import os
import joblib
import pandas as pd
from typing import Literal
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error

try:
    from xgboost import XGBRegressor
    XGB_AVAILABLE = True
except ImportError:
    XGB_AVAILABLE = False

MODEL_PATH = "trained_model.pkl"
DATA_PATH = "vridhi_final_dataset_FIXED.csv"


class DemandModel:

    def __init__(self, model_type: Literal["rf", "xgb"] = "rf"):
        self.model_type = model_type
        self.model = None

    def train(self):

        if not os.path.exists(DATA_PATH):
            raise FileNotFoundError("Dataset not found.")

        data = pd.read_csv(DATA_PATH)

        features = ["category", "price", "marketing_spend", "external_factor"]
        target = "sales"

        X = data[features]
        y = data[target]

        categorical_features = ["category"]
        numeric_features = ["price", "marketing_spend", "external_factor"]

        preprocessor = ColumnTransformer(
            transformers=[
                ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
                ("num", "passthrough", numeric_features)
            ]
        )

        if self.model_type == "rf":
            regressor = RandomForestRegressor(n_estimators=300)
        elif self.model_type == "xgb":
            if not XGB_AVAILABLE:
                raise ImportError("Install xgboost first.")
            regressor = XGBRegressor(n_estimators=300)
        else:
            raise ValueError("Invalid model type")

        pipeline = Pipeline(
            steps=[("preprocessor", preprocessor),
                   ("regressor", regressor)]
        )

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2
        )

        pipeline.fit(X_train, y_train)
        preds = pipeline.predict(X_test)

        mae = mean_absolute_error(y_test, preds)

        joblib.dump(pipeline, MODEL_PATH)
        self.model = pipeline

        return {"status": "trained_on_real_data", "mae": mae}

    def load(self):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError("Model not trained.")
        self.model = joblib.load(MODEL_PATH)

    def predict(self, category, price, marketing_spend, external_factor):
        if self.model is None:
            self.load()

        df = pd.DataFrame([{
            "category": category,
            "price": price,
            "marketing_spend": marketing_spend,
            "external_factor": external_factor
        }])

        return float(self.model.predict(df)[0])
