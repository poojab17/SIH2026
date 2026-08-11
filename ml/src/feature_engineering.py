import pandas as pd
import numpy as np

COLUMN_MAPPING = {
    "MinimumTemp": "MinimumTemperature",
    "MaximumTemp": "MaximumTemperature",
    "WindGustDir": "WindGustDirection",
    "WindDir9am": "WindDirection9am",
    "WindDir3pm": "WindDirection3pm",
    "Temp9am": "Temperature9am",
    "Temp3pm": "Temperature3pm",
}

def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize column names to match the dataset schema."""
    return df.rename(columns=COLUMN_MAPPING)

def get_season(month: int) -> int:
    """Map month (1-12) to Meteorological Season index (1: Winter, 2: Pre-Monsoon, 3: Monsoon, 4: Post-Monsoon)."""
    if month in [12, 1, 2]:
        return 1  # Winter
    elif month in [3, 4, 5]:
        return 2  # Pre-Monsoon / Summer
    elif month in [6, 7, 8, 9]:
        return 3  # Monsoon
    else:
        return 4  # Post-Monsoon

def add_meteorological_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Perform feature engineering to create derived meteorological features.
    Does NOT use target or future information.
    """
    df = df.copy()
    df = standardize_columns(df)

    # Derived Meteorological Features
    if "MaximumTemperature" in df.columns and "MinimumTemperature" in df.columns:
        df["TemperatureRange"] = df["MaximumTemperature"] - df["MinimumTemperature"]
    else:
        df["TemperatureRange"] = np.nan

    if "Humidity3pm" in df.columns and "Humidity9am" in df.columns:
        df["HumidityChange"] = df["Humidity3pm"] - df["Humidity9am"]
    else:
        df["HumidityChange"] = np.nan

    if "Pressure3pm" in df.columns and "Pressure9am" in df.columns:
        df["PressureChange"] = df["Pressure3pm"] - df["Pressure9am"]
    else:
        df["PressureChange"] = np.nan

    if "WindSpeed3pm" in df.columns and "WindSpeed9am" in df.columns:
        df["WindSpeedChange"] = df["WindSpeed3pm"] - df["WindSpeed9am"]
    else:
        df["WindSpeedChange"] = np.nan

    if "Cloud3pm" in df.columns and "Cloud9am" in df.columns:
        df["CloudChange"] = df["Cloud3pm"] - df["Cloud9am"]
    else:
        df["CloudChange"] = np.nan

    # Temporal features (if Date is present)
    if "Date" in df.columns:
        date_series = pd.to_datetime(df["Date"], format="%d-%m-%Y", errors="coerce")
        if date_series.isnull().all():
            date_series = pd.to_datetime(df["Date"], errors="coerce")

        df["Year"] = date_series.dt.year
        df["Month"] = date_series.dt.month
        df["Day"] = date_series.dt.day
        df["DayOfWeek"] = date_series.dt.dayofweek
        df["DayOfYear"] = date_series.dt.dayofyear
        df["Season"] = date_series.dt.month.apply(lambda m: get_season(m) if pd.notnull(m) else np.nan)
    else:
        # Default temporal values for single prediction inference if Date not provided
        df["Month"] = df.get("Month", 7)
        df["Day"] = df.get("Day", 15)
        df["DayOfWeek"] = df.get("DayOfWeek", 2)
        df["DayOfYear"] = df.get("DayOfYear", 196)
        df["Season"] = df.get("Season", 3)

    return df
