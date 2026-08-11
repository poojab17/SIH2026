import pathlib
import pandas as pd
import numpy as np
import joblib

from .feature_engineering import add_meteorological_features, standardize_columns
from .preprocessing import get_feature_lists, NUMERIC_FEATURES, CATEGORICAL_FEATURES

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
MODEL_DIR = BASE_DIR / "ml" / "models"
MODEL_PATH = MODEL_DIR / "best_model.joblib"
PIPELINE_PATH = MODEL_DIR / "preprocessing_pipeline.joblib"

_model = None
_preprocessor = None

def load_artifacts():
    """Load model and preprocessor artifacts into global cache."""
    global _model, _preprocessor
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(f"Model file not found at: {MODEL_PATH}. Please run training first.")
        _model = joblib.load(MODEL_PATH)
    if _preprocessor is None:
        if not PIPELINE_PATH.exists():
            raise FileNotFoundError(f"Pipeline file not found at: {PIPELINE_PATH}. Please run training first.")
        _preprocessor = joblib.load(PIPELINE_PATH)
    return _model, _preprocessor

def get_risk_level(risk_score: int) -> str:
    """Map risk score (0-100) to DEMO risk level string."""
    if risk_score <= 39:
        return "LOW"
    elif risk_score <= 69:
        return "MEDIUM"
    else:
        return "HIGH"

def predict(weather_data: dict) -> dict:
    """
    Independent prediction function for Cloudburst Prediction System.

    Input Example:
    {
        "MinimumTemp": 24.5,
        "MaximumTemp": 31.2,
        "Rainfall": 42.5,
        "WindGustSpeed": 35.0,
        "WindSpeed9am": 18.0,
        "WindSpeed3pm": 24.0,
        "Humidity9am": 82.0,
        "Humidity3pm": 94.0,
        "Pressure9am": 997.5,
        "Pressure3pm": 995.8,
        "Cloud9am": 8.0,
        "Cloud3pm": 9.0,
        "Temp9am": 27.0,
        "Temp3pm": 29.5
    }

    Output Example:
    {
        "cloudburst_probability": 0.87,
        "risk_score": 87,
        "risk_level": "HIGH",
        "prediction": "Cloudburst"
    }
    """
    model, preprocessor = load_artifacts()

    # Convert dictionary input to DataFrame
    df_raw = pd.DataFrame([weather_data])

    # Standardize column aliases & run feature engineering
    df_clean = standardize_columns(df_raw)
    df_feat = add_meteorological_features(df_clean)

    # Ensure all required numeric and categorical columns are present
    for col in NUMERIC_FEATURES:
        if col not in df_feat.columns:
            df_feat[col] = np.nan

    for col in CATEGORICAL_FEATURES:
        if col not in df_feat.columns:
            df_feat[col] = "Missing"

    # Arrange features in strict preprocessor order
    num_cols = NUMERIC_FEATURES
    cat_cols = CATEGORICAL_FEATURES
    feature_cols = num_cols + cat_cols

    X_input = df_feat[feature_cols]

    # Preprocess feature vector
    X_proc = preprocessor.transform(X_input)

    # Calculate cloudburst probability using model
    prob = float(model.predict_proba(X_proc)[0, 1])
    prob_rounded = round(prob, 4)

    # Calculate Risk Score (0 - 100)
    risk_score = int(round(prob_rounded * 100))
    risk_score = max(0, min(100, risk_score))

    # Risk Level mapping
    risk_level = get_risk_level(risk_score)

    # Final prediction string label
    prediction_label = "Cloudburst" if prob_rounded >= 0.5 else "No Cloudburst"

    return {
        "cloudburst_probability": prob_rounded,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "prediction": prediction_label
    }

if __name__ == "__main__":
    # Test script standalone call
    sample_input = {
        "MinimumTemp": 24.5,
        "MaximumTemp": 31.2,
        "Rainfall": 42.5,
        "WindGustSpeed": 35.0,
        "WindSpeed9am": 18.0,
        "WindSpeed3pm": 24.0,
        "Humidity9am": 82.0,
        "Humidity3pm": 94.0,
        "Pressure9am": 997.5,
        "Pressure3pm": 995.8,
        "Cloud9am": 8.0,
        "Cloud3pm": 9.0,
        "Temp9am": 27.0,
        "Temp3pm": 29.5
    }
    result = predict(sample_input)
    print("\nSample Prediction Output:")
    print(result)
