# Cloudburst Prediction System (Tabular ML - Version 1)

## 1. Project Overview
The **Cloudburst Prediction System** is a machine learning platform designed to provide early warnings for extreme convective rainfall and cloudburst events. This repository contains the complete tabular Machine Learning (ML) pipeline developed for **Version 1** of the Smart India Hackathon (SIH) prototype.

---

## 2. SIH Problem Statement
Cloudbursts are sudden, violent localized rainfall events causing extreme flooding, flash floods, and devastation in mountain and sub-Himalayan regions. Standard weather forecasts often miss localized convective triggers. The goal of this project is to build an accurate, transparent, and explainable Machine Learning system that leverages surface meteorological indicators to evaluate cloudburst probability and issue localized risk alerts.

---

## 3. Machine Learning Objective
The ML objective is to learn the mapping from current surface weather observations to next-day cloudburst event occurrence:

$$\text{Current Weather Conditions} \longrightarrow \mathbf{\text{ML Pipeline}} \longrightarrow \text{Prediction of Cloudburst Tomorrow}$$

The system computes:
1. **Cloudburst Probability**: $p \in [0.0, 1.0]$
2. **Risk Score**: $\text{Score} = \text{round}(p \times 100) \in [0, 100]$
3. **Risk Level**: `LOW` (0–39), `MEDIUM` (40–69), or `HIGH` (70–100)
4. **Final Prediction Label**: `"Cloudburst"` vs `"No Cloudburst"`

---

## 4. Dataset Description
- **Source File**: `weather_india_demo.csv`
- **Total Records**: 145,460 rows
- **Total Features**: 23 columns
- **Meteorological Observations**: Temperature (Min/Max/9am/3pm), Humidity (9am/3pm), Atmospheric Pressure (9am/3pm), Cloud Cover (9am/3pm), Wind Speed & Gust Speed, Wind Directions, Rainfall, Evaporation, and Sunshine hours.

---

## 5. Demo Dataset Limitation
> [!IMPORTANT]
> "The current dataset is used for prototype/ML pipeline development. Indian locations are used as demo labels, while the underlying meteorological observations originate from the source dataset. Real Indian meteorological data will be integrated in a future production version."

---

## 6. Input Features
The ML model consumes surface meteorological features:
- `MinimumTemperature`, `MaximumTemperature`
- `Rainfall`, `Evaporation`, `Sunshine`
- `WindGustSpeed`, `WindSpeed9am`, `WindSpeed3pm`
- `Humidity9am`, `Humidity3pm`
- `Pressure9am`, `Pressure3pm`
- `Cloud9am`, `Cloud3pm`
- `Temperature9am`, `Temperature3pm`
- Categorical directions: `WindGustDirection`, `WindDirection9am`, `WindDirection3pm`

*Note: The `Location` column is retained in dataset records for API/frontend output but excluded from model input features in Version 1 to focus purely on physical meteorological dynamics.*

---

## 7. Target Variable
- **Target Column**: `CloudBurstTomorrow`
- **Classes**:
  - `No` $\rightarrow 0$ (75.8% of non-null observations)
  - `Yes` $\rightarrow 1$ (21.9% of non-null observations)
- Missing target rows (2.25%) are removed during training and evaluation.

---

## 8. Data Preprocessing
Preprocessing is executed strictly via Scikit-Learn `ColumnTransformer` and `Pipeline` fitted **ONLY** on the training set to prevent data leakage:
- **Numerical Pipeline**: Median Imputation + `StandardScaler`
- **Categorical Pipeline**: Most-Frequent Imputation + `OneHotEncoder(handle_unknown='ignore')`

---

## 9. Feature Engineering
Engineered meteorological delta parameters (`src/feature_engineering.py`):
- `TemperatureRange` = `MaximumTemperature - MinimumTemperature`
- `HumidityChange` = `Humidity3pm - Humidity9am`
- `PressureChange` = `Pressure3pm - Pressure9am`
- `WindSpeedChange` = `WindSpeed3pm - WindSpeed9am`
- `CloudChange` = `Cloud3pm - Cloud9am`
- **Temporal Features**: `Month`, `Day`, `DayOfWeek`, `DayOfYear`, `Season`

---

## 10. Machine Learning Models
Three classical tabular models are trained and benchmarked:
1. **Logistic Regression**: Linear baseline (`class_weight='balanced'`)
2. **Random Forest Classifier**: Non-linear ensemble (`class_weight='balanced'`, 100 trees)
3. **XGBoost Classifier**: Gradient boosted decision trees (`scale_pos_weight` tuned to class imbalance)

---

## 11. Class Imbalance Handling
The dataset exhibits imbalance (~3.5:1 ratio of No to Yes).
- **Logistic Regression / Random Forest**: Handled using `class_weight='balanced'`.
- **XGBoost**: Handled using `scale_pos_weight = count(negative) / count(positive)` calculated dynamically from training set labels.

---

## 12. Evaluation Metrics
Models are evaluated using multiple metrics:
- **Accuracy**
- **Precision**
- **Recall** (Sensitivity / True Positive Rate - critical to minimize false negatives)
- **F1-Score** (Harmonic mean of Precision and Recall)
- **ROC-AUC** (Area under ROC Curve)
- **PR-AUC** (Precision-Recall Area under Curve)
- **Confusion Matrix**: $TN, FP, FN, TP$

---

## 13. Model Comparison
Results generated automatically by `src/evaluate.py` on the test set are saved in `results/model_comparison.csv`.

---

## 14. Model Explainability
Explainability is powered by **SHAP (SHapley Additive exPlanations)** and Gini/Gain Feature Importances:
- Feature importance visualization saved to `results/feature_importance.png`.
- SHAP summary plot saved to `results/shap_summary.png`.
- Top driving indicators include afternoon humidity (`Humidity3pm`), barometric pressure drops (`Pressure3pm`, `PressureChange`), cloud fraction (`Cloud3pm`), and wind gust velocities.

---

## 15. How to Run the Pipeline

### Installation
```bash
pip install -r ml/requirements.txt
```

### Training
To perform chronological data splitting, feature engineering, and model training:
```bash
python ml/src/train.py
```

### Evaluation
To evaluate trained models, save metrics, generate plots, and select `best_model.joblib`:
```bash
python ml/src/evaluate.py
```

### Independent Inference
```python
from ml.src.predict import predict

sample_weather = {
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

result = predict(sample_weather)
print(result)
```

---

## 16. FastAPI Integration Instructions
The prediction module `ml.src.predict` is completely decoupled and ready for FastAPI:

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from ml.src.predict import predict

app = FastAPI(title="Cloudburst Prediction API")

class WeatherInput(BaseModel):
    MinimumTemp: float
    MaximumTemp: float
    Rainfall: float
    WindGustSpeed: float
    WindSpeed9am: float
    WindSpeed3pm: float
    Humidity9am: float
    Humidity3pm: float
    Pressure9am: float
    Pressure3pm: float
    Cloud9am: float
    Cloud3pm: float
    Temp9am: float
    Temp3pm: float

@app.post("/predict")
def predict_cloudburst(data: WeatherInput):
    try:
        response = predict(data.dict())
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 17. Future Scope & Improvements
1. **Real Indian Meteorological Integration**: Integrate high-resolution IMD (India Meteorological Department) station grid data.
2. **Location-based Spatial Modeling**: Incorporate elevation, topography, mountain slope angle, and station lat/lon embeddings.
3. **Threshold Calibration**: Fine-tune operational risk warning thresholds (`LOW`, `MEDIUM`, `HIGH`) with meteorological domain specialists.
