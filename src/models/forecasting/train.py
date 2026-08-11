import os
import pandas as pd
from sklearn.metrics import roc_auc_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from src.features.rolling_features import (
    compute_rolling_features,
    compute_health_features,
    compute_seasonal_detrend_features,
)
from src.models.forecasting.failure_risk_model import FailureRiskModel, create_failure_labels

MODEL_DIR = "src/models/forecasting/artifacts"

def prepare_features(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    df = compute_rolling_features(df, value_col="vibration_rms_mm_s")
    df = compute_rolling_features(df, value_col="temperature_celsius")
    df = compute_health_features(df)
    df = compute_seasonal_detrend_features(df, value_col="vibration_rms_mm_s")
    df = compute_seasonal_detrend_features(df, value_col="temperature_celsius")
    df = create_failure_labels(df, horizon_minutes=1440)
    return df

def train_and_evaluate(csv_path: str, model_name: str = "failure_risk_v1"):
    print(f"Loading and preparing features from {csv_path} ...")
    df = prepare_features(csv_path)

    df_clean = df.dropna(subset=["failure_within_24h"])
    train_df, test_df = train_test_split(
        df_clean,
        test_size=0.2,
        stratify=df_clean["failure_within_24h"],
        random_state=42
    )

    print(f"Train rows: {len(train_df)}, Test rows: {len(test_df)}")
    print(f"Train positive rate: {train_df['failure_within_24h'].mean():.3f}")

    print("Training XGBoost failure risk model ...")
    model = FailureRiskModel()
    model.fit(train_df)

    eval_df = test_df.dropna(subset=["failure_within_24h"] + model.feature_columns)
    y_true = eval_df["failure_within_24h"]
    y_proba = model.predict_proba(eval_df)

    auroc = roc_auc_score(y_true, y_proba)
    print(f"\n=== Evaluation (test set) ===")
    print(f"AUROC: {auroc:.3f}")

    print(f"\n=== Threshold sweep ===")
    for threshold in [0.5, 0.3, 0.2, 0.1, 0.05]:
        y_pred = (y_proba >= threshold).astype(int)
        precision = precision_score(y_true, y_pred, zero_division=0)
        recall = recall_score(y_true, y_pred, zero_division=0)
        print(f"Threshold {threshold}: Precision={precision:.3f}, Recall={recall:.3f}")

    os.makedirs(MODEL_DIR, exist_ok=True)
    model_path = os.path.join(MODEL_DIR, f"{model_name}.joblib")
    model.save(model_path)
    print(f"\nModel saved to {model_path}")

    return model, eval_df

if __name__ == "__main__":
    train_and_evaluate("data/synthetic/Motor_07_30days.csv")