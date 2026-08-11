import os
import pathlib
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
import joblib

from .feature_engineering import add_meteorological_features, standardize_columns

NUMERIC_FEATURES = [
    "MinimumTemperature",
    "MaximumTemperature",
    "Rainfall",
    "Evaporation",
    "Sunshine",
    "WindGustSpeed",
    "WindSpeed9am",
    "WindSpeed3pm",
    "Humidity9am",
    "Humidity3pm",
    "Pressure9am",
    "Pressure3pm",
    "Cloud9am",
    "Cloud3pm",
    "Temperature9am",
    "Temperature3pm",
    "TemperatureRange",
    "HumidityChange",
    "PressureChange",
    "WindSpeedChange",
    "CloudChange",
    "Month",
    "Day",
    "DayOfWeek",
    "DayOfYear",
    "Season",
]

CATEGORICAL_FEATURES = [
    "WindGustDirection",
    "WindDirection9am",
    "WindDirection3pm",
    "CloudBurst Today",
]

TARGET_COL = "CloudBurstTomorrow"

def load_raw_data(filepath: str) -> pd.DataFrame:
    """Load raw dataset from CSV file."""
    df = pd.read_csv(filepath)
    df = standardize_columns(df)
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean dataset:
    1. Parse and standardize column names.
    2. Add engineered features.
    3. Encode target variable ('No' -> 0, 'Yes' -> 1).
    4. Remove rows where target variable is NaN.
    5. Encode 'CloudBurst Today' if present.
    """
    df = standardize_columns(df)
    df = add_meteorological_features(df)

    # Encode CloudBurst Today if present
    if "CloudBurst Today" in df.columns:
        df["CloudBurst Today"] = df["CloudBurst Today"].map({"No": "No", "Yes": "Yes"})
        df["CloudBurst Today"] = df["CloudBurst Today"].fillna("Missing")

    # Clean target
    if TARGET_COL in df.columns:
        # Drop rows where target is NaN
        df = df.dropna(subset=[TARGET_COL]).copy()
        # Map string target to binary integer
        df[TARGET_COL] = df[TARGET_COL].map({"No": 0, "Yes": 1, 0: 0, 1: 1})
        df[TARGET_COL] = df[TARGET_COL].astype(int)

    return df

def get_feature_lists(df: pd.DataFrame):
    """Get list of available numerical and categorical features present in DataFrame."""
    num_cols = [c for c in NUMERIC_FEATURES if c in df.columns]
    cat_cols = [c for c in CATEGORICAL_FEATURES if c in df.columns]
    return num_cols, cat_cols

def build_preprocessing_pipeline(num_cols: list, cat_cols: list) -> ColumnTransformer:
    """Build Scikit-Learn ColumnTransformer pipeline for tabular features."""
    num_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    cat_pipeline = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", num_pipeline, num_cols),
            ("cat", cat_pipeline, cat_cols)
        ],
        remainder="drop"
    )

    return preprocessor

def get_feature_names_out(preprocessor: ColumnTransformer, num_cols: list, cat_cols: list) -> list:
    """Extract feature names out of fitted ColumnTransformer."""
    feature_names = list(num_cols)
    if cat_cols and "cat" in preprocessor.named_transformers_:
        cat_encoder = preprocessor.named_transformers_["cat"].named_steps["encoder"]
        cat_feature_names = list(cat_encoder.get_feature_names_out(cat_cols))
        feature_names.extend(cat_feature_names)
    return feature_names

def save_pipeline(pipeline, filepath: str):
    """Save preprocessing pipeline object using joblib."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    joblib.dump(pipeline, filepath)
    print(f"Preprocessing pipeline saved to: {filepath}")

def load_pipeline(filepath: str):
    """Load preprocessing pipeline object from joblib file."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Pipeline file not found at: {filepath}")
    return joblib.load(filepath)
