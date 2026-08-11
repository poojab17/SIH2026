import os
import pathlib
import pandas as pd
import numpy as np
import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier

from .preprocessing import (
    load_raw_data,
    clean_data,
    get_feature_lists,
    build_preprocessing_pipeline,
    save_pipeline,
    TARGET_COL,
)

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent.parent
DATA_PATH = BASE_DIR / "weather_india_demo.csv"
MODEL_DIR = BASE_DIR / "ml" / "models"
PROCESSED_DATA_DIR = BASE_DIR / "ml" / "data" / "processed"

def run_training_pipeline():
    print("=" * 60)
    print("STARTING CLOUDBURST PREDICTION ML TRAINING PIPELINE (V1)")
    print("=" * 60)

    # 1. Load Data
    print(f"\n[1/6] Loading dataset from: {DATA_PATH}")
    df_raw = load_raw_data(str(DATA_PATH))
    print(f"Raw Dataset Shape: {df_raw.shape[0]} rows, {df_raw.shape[1]} columns")

    # 2. Clean & Preprocess Data
    print("\n[2/6] Cleaning data and engineering meteorological features...")
    df_clean = clean_data(df_raw)
    print(f"Cleaned Dataset Shape (after dropping missing targets): {df_clean.shape[0]} rows, {df_clean.shape[1]} columns")

    # Save processed CSV
    os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)
    processed_csv_path = PROCESSED_DATA_DIR / "processed_weather.csv"
    df_clean.to_csv(processed_csv_path, index=False)
    print(f"Processed dataset saved to: {processed_csv_path}")

    # 3. Chronological Train / Val / Test Split
    print("\n[3/6] Performing Chronological Train (70%) / Validation (15%) / Test (15%) Split...")
    # Convert date to datetime and sort chronologically
    df_clean["Date_dt"] = pd.to_datetime(df_clean["Date"], format="%d-%m-%Y", errors="coerce")
    if df_clean["Date_dt"].isnull().all():
        df_clean["Date_dt"] = pd.to_datetime(df_clean["Date"], errors="coerce")

    df_sorted = df_clean.sort_values(by="Date_dt").reset_index(drop=True)
    df_sorted = df_sorted.drop(columns=["Date_dt"])

    n_total = len(df_sorted)
    n_train = int(n_total * 0.70)
    n_val = int(n_total * 0.15)

    train_df = df_sorted.iloc[:n_train].copy()
    val_df = df_sorted.iloc[n_train:n_train + n_val].copy()
    test_df = df_sorted.iloc[n_train + n_val:].copy()

    print(f"  - Train Set:      {len(train_df)} rows ({len(train_df)/n_total*100:.1f}%) | Range: {train_df['Date'].iloc[0]} to {train_df['Date'].iloc[-1]}")
    print(f"  - Validation Set: {len(val_df)} rows ({len(val_df)/n_total*100:.1f}%) | Range: {val_df['Date'].iloc[0]} to {val_df['Date'].iloc[-1]}")
    print(f"  - Test Set:       {len(test_df)} rows ({len(test_df)/n_total*100:.1f}%) | Range: {test_df['Date'].iloc[0]} to {test_df['Date'].iloc[-1]}")

    num_cols, cat_cols = get_feature_lists(df_sorted)
    feature_cols = num_cols + cat_cols

    X_train = train_df[feature_cols]
    y_train = train_df[TARGET_COL].values

    X_val = val_df[feature_cols]
    y_val = val_df[TARGET_COL].values

    X_test = test_df[feature_cols]
    y_test = test_df[TARGET_COL].values

    # 4. Fit Preprocessing Pipeline ONLY on Training Data
    print("\n[4/6] Fitting Preprocessing Pipeline (Scikit-Learn ColumnTransformer) on Training Set ONLY...")
    preprocessor = build_preprocessing_pipeline(num_cols, cat_cols)
    X_train_proc = preprocessor.fit_transform(X_train)
    X_val_proc = preprocessor.transform(X_val)
    X_test_proc = preprocessor.transform(X_test)

    # Save preprocessing pipeline
    os.makedirs(MODEL_DIR, exist_ok=True)
    pipeline_save_path = MODEL_DIR / "preprocessing_pipeline.joblib"
    save_pipeline(preprocessor, str(pipeline_save_path))

    # 5. Class Imbalance Analysis
    neg_count = np.sum(y_train == 0)
    pos_count = np.sum(y_train == 1)
    scale_pos_weight = neg_count / max(1, pos_count)
    print(f"\n[5/6] Training Class Distribution: Class 0 (No) = {neg_count}, Class 1 (Yes) = {pos_count}")
    print(f"  - Calculated scale_pos_weight for XGBoost: {scale_pos_weight:.3f}")

    # 6. Train Models
    print("\n[6/6] Training Baseline & Tree Models...")
    
    # Model 1: Logistic Regression
    print("  - [Model 1/3] Logistic Regression (class_weight='balanced')...")
    model_lr = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
    model_lr.fit(X_train_proc, y_train)

    # Model 2: Random Forest
    print("  - [Model 2/3] Random Forest Classifier (class_weight='balanced')...")
    model_rf = RandomForestClassifier(n_estimators=100, class_weight="balanced", random_state=42, n_jobs=-1)
    model_rf.fit(X_train_proc, y_train)

    # Model 3: XGBoost Classifier
    print("  - [Model 3/3] XGBoost Classifier (scale_pos_weight)...")
    model_xgb = XGBClassifier(
        n_estimators=150,
        learning_rate=0.08,
        max_depth=6,
        scale_pos_weight=scale_pos_weight,
        random_state=42,
        n_jobs=-1,
        eval_metric="logloss"
    )
    model_xgb.fit(X_train_proc, y_train)

    # Save trained models
    joblib.dump(model_lr, MODEL_DIR / "logistic_regression.joblib")
    joblib.dump(model_rf, MODEL_DIR / "random_forest.joblib")
    joblib.dump(model_xgb, MODEL_DIR / "xgboost.joblib")

    print("\nTraining completed successfully! Model joblib files created in models/")
    return {
        "preprocessor": preprocessor,
        "models": {
            "Logistic Regression": model_lr,
            "Random Forest": model_rf,
            "XGBoost": model_xgb
        },
        "datasets": {
            "X_train": X_train, "y_train": y_train, "X_train_proc": X_train_proc,
            "X_val": X_val, "y_val": y_val, "X_val_proc": X_val_proc,
            "X_test": X_test, "y_test": y_test, "X_test_proc": X_test_proc,
            "num_cols": num_cols, "cat_cols": cat_cols, "feature_cols": feature_cols
        }
    }

if __name__ == "__main__":
    run_training_pipeline()
