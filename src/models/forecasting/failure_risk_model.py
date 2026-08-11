import joblib
import numpy as np
import pandas as pd
import xgboost as xgb

FEATURE_COLUMNS = [
    "vibration_rms_mm_s_zscore",
    "vibration_rms_mm_s_mean_2h",
    "vibration_rms_mm_s_std_2h",
    "vibration_rms_mm_s_diff_zscore",
    "temperature_celsius_zscore",
    "temperature_celsius_mean_2h",
    "temperature_celsius_std_2h",
    "temperature_celsius_diff_zscore",
]

def create_failure_labels(df: pd.DataFrame, horizon_minutes: int = 1440) -> pd.DataFrame:
    """
    Creates a binary label: will an incident (any non-'normal' ground_truth_label)
    occur within the next `horizon_minutes`? Uses only past/current info to build
    the label lookahead window without leaking features from the future.
    """
    df = df.copy()
    is_incident = (df["ground_truth_label"] != "normal").astype(int)

    # Look ahead: for each row, check if any incident occurs in the next horizon_minutes
    future_window = is_incident[::-1].rolling(window=horizon_minutes, min_periods=1).max()[::-1]
    df["failure_within_24h"] = future_window.astype(int)

    # Exclude rows that are THEMSELVES already inside an incident (we want to predict
    # the onset from healthy/pre-incident states, not from within the incident itself)
    df["failure_within_24h"] = df["failure_within_24h"].where(is_incident == 0, other=np.nan)

    return df

class FailureRiskModel:
    def __init__(self, random_state: int = 42, scale_pos_weight: float = 10.0):
        self.model = xgb.XGBClassifier(
            n_estimators=200,
            max_depth=4,
            learning_rate=0.05,
            eval_metric="logloss",
            random_state=random_state,
            scale_pos_weight=scale_pos_weight
        )
        self.feature_columns = FEATURE_COLUMNS
        self.is_fitted = False

    def fit(self, df: pd.DataFrame, label_col: str = "failure_within_24h"):
        train_df = df.dropna(subset=[label_col] + self.feature_columns)
        X = train_df[self.feature_columns]
        y = train_df[label_col]
        self.model.fit(X, y)
        self.is_fitted = True
        return self

    def predict_proba(self, df: pd.DataFrame) -> np.ndarray:
        if not self.is_fitted:
            raise RuntimeError("Model must be fitted before predicting.")
        X = df[self.feature_columns].fillna(0)
        return self.model.predict_proba(X)[:, 1]

    def predict(self, df: pd.DataFrame, threshold: float = 0.1) -> np.ndarray:
        proba = self.predict_proba(df)
        return (proba >= threshold).astype(int)
    
    def save(self, path: str):
        joblib.dump(self, path)

    @staticmethod
    def load(path: str):
        return joblib.load(path)