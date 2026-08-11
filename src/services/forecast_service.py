import uuid
import pandas as pd
from sqlalchemy.orm import Session
from src.common.models import Forecast
from src.models.forecasting.failure_risk_model import FailureRiskModel
from src.features.rolling_features import (
    compute_rolling_features,
    compute_health_features,
    compute_seasonal_detrend_features,
)
from src.services.anomaly_service import fetch_telemetry_as_wide_df

MODEL_PATH = "src/models/forecasting/artifacts/failure_risk_v1.joblib"

_model_cache = None

def get_forecast_model() -> FailureRiskModel:
    global _model_cache
    if _model_cache is None:
        _model_cache = FailureRiskModel.load(MODEL_PATH)
    return _model_cache

def forecast_failure_risk(db: Session, asset_id: uuid.UUID, window_minutes: int = 5760) -> dict:
    df = fetch_telemetry_as_wide_df(db, asset_id, window_minutes)

    if df.empty or "vibration_rms_mm_s" not in df.columns or "temperature_celsius" not in df.columns:
        return {"error": "Not enough telemetry history"}

    df = compute_rolling_features(df, value_col="vibration_rms_mm_s")
    df = compute_rolling_features(df, value_col="temperature_celsius")
    df = compute_health_features(df)
    df = compute_seasonal_detrend_features(df, value_col="vibration_rms_mm_s")
    df = compute_seasonal_detrend_features(df, value_col="temperature_celsius")

    model = get_forecast_model()
    df = df.dropna(subset=model.feature_columns)

    if df.empty:
        return {"error": "Not enough clean data after feature engineering"}

    latest = df.iloc[[-1]]
    probability = float(model.predict_proba(latest)[0])

    return {
        "asset_id": str(asset_id),
        "timestamp": str(latest["timestamp"].iloc[0]),
        "failure_probability_next_24h": round(probability, 4),
        "risk_level": "high" if probability > 0.5 else "medium" if probability > 0.2 else "low"
    }

def persist_forecast(db: Session, asset_id: uuid.UUID, forecast_result: dict, model_version: str = "failure_risk_v1") -> uuid.UUID:
    forecast = Forecast(
        asset_id=asset_id,
        forecast_type="failure_risk",
        horizon_hours=24,
        predicted_probability=forecast_result["failure_probability_next_24h"],
        estimated_impact={"risk_level": forecast_result["risk_level"]},
        model_version=model_version
    )
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast.forecast_id