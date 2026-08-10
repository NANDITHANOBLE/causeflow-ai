from typing import List, Dict
from src.models.causal.graph_builder import build_manufacturing_causal_graph, get_upstream_factors

FEATURE_TO_SYMPTOM = {
    "vibration_rms_mm_s_diff_zscore": "vibration_increase",
    "temperature_celsius_diff_zscore": "motor_temperature_increase",
}

# Only these are TRUE actionable root causes - intermediate symptom nodes
# (vibration_increase, motor_temperature_increase, etc.) are excluded from
# final results since they are effects, not root causes themselves.
ROOT_CAUSE_FACTORS = {
    "bearing_wear",
    "cooling_efficiency_drop",
    "ambient_humidity",
    "conveyor_speed",
    "raw_material_quality",
}

EVIDENCE_TEMPLATES = {
    "bearing_wear": "Vibration signature shows sustained deviation consistent with bearing degradation.",
    "cooling_efficiency_drop": "Temperature rise pattern consistent with reduced cooling effectiveness.",
    "ambient_humidity": "Environmental humidity may be reducing cooling system efficiency.",
    "conveyor_speed": "Current conveyor speed setting may be contributing to quality variation.",
    "raw_material_quality": "Raw material batch variation may be contributing to observed effects.",
}

def rank_root_causes(affected_features: Dict[str, float], maintenance_days_since: int = None) -> List[dict]:
    """
    Given the affected features from an anomaly/incident (feature_name -> diff_zscore value),
    ranks likely root causes using the causal graph plus a transparent scoring formula:

    Root Cause Score =
        0.35 * causal_graph_strength
      + 0.25 * temporal_precedence_score (approximated by feature magnitude here)
      + 0.20 * anomaly_feature_importance
      + 0.10 * historical_incident_similarity (placeholder, not yet implemented)
      + 0.10 * maintenance_risk_score

    Only true root-cause factors (leaf nodes in ROOT_CAUSE_FACTORS) are returned -
    intermediate symptom nodes like vibration_increase are used internally for
    graph traversal but excluded from final results.
    """
    graph = build_manufacturing_causal_graph()

    triggered_symptoms = []
    for feature_name, value in affected_features.items():
        symptom = FEATURE_TO_SYMPTOM.get(feature_name)
        if symptom and abs(value) > 1.5:
            triggered_symptoms.append((symptom, abs(value)))

    if not triggered_symptoms:
        return []

    triggered_symptom_names = {s for s, _ in triggered_symptoms}
    candidate_scores = {}

    for symptom, magnitude in triggered_symptoms:
        upstream = get_upstream_factors(graph, symptom)
        for factor, distance in upstream:
            # Skip intermediate symptom nodes - only score true root-cause factors
            if factor not in ROOT_CAUSE_FACTORS:
                continue

            causal_graph_strength = 1.0 / (1 + distance)
            anomaly_feature_importance = min(magnitude / 5.0, 1.0)
            temporal_precedence_score = anomaly_feature_importance

            maintenance_risk_score = 0.0
            if factor == "bearing_wear" and maintenance_days_since is not None:
                if "vibration_increase" in triggered_symptom_names:
                    maintenance_risk_score = min(maintenance_days_since / 400.0, 1.0)

            score = (
                0.35 * causal_graph_strength
                + 0.25 * temporal_precedence_score
                + 0.20 * anomaly_feature_importance
                + 0.10 * 0.0
                + 0.10 * maintenance_risk_score
            )

            # Penalize bearing_wear if its primary/direct symptom (vibration) never
            # triggered - it can still reach motor_temperature_increase directly in
            # the graph, but without vibration evidence it's weakly supported.
            if factor == "bearing_wear" and "vibration_increase" not in triggered_symptom_names:
                score *= 0.5

            if factor not in candidate_scores or score > candidate_scores[factor]:
                candidate_scores[factor] = score

    ranked = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)

    results = []
    for rank, (factor, score) in enumerate(ranked, start=1):
        results.append({
            "rank": rank,
            "factor_name": factor,
            "confidence": round(min(score, 1.0), 3),
            "evidence": [EVIDENCE_TEMPLATES.get(factor, f"Contributing factor: {factor}")],
        })

    return results