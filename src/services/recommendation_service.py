import uuid
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from src.common.models import Recommendation
from src.rules.safety_engine import evaluate_safety_rules

# Maps root-cause factors to candidate recommended actions.
# Each action has estimated benefit/cost metadata used for ranking.
ACTION_CATALOG = {
    "bearing_wear": [
        {
            "action_type": "schedule_inspection",
            "action_description": "Schedule bearing inspection within 8 hours",
            "expected_risk_reduction": 0.48,
            "estimated_downtime_minutes": 25,
            "estimated_cost": 150,
        },
        {
            "action_type": "replace_bearing",
            "action_description": "Replace bearing at next scheduled maintenance window",
            "expected_risk_reduction": 0.85,
            "estimated_downtime_minutes": 120,
            "estimated_cost": 900,
        },
    ],
    "cooling_efficiency_drop": [
        {
            "action_type": "increase_cooling_flow",
            "action_description": "Increase cooling flow rate to restore efficiency",
            "expected_risk_reduction": 0.55,
            "estimated_downtime_minutes": 10,
            "estimated_cost": 80,
        },
        {
            "action_type": "reduce_conveyor_speed",
            "action_description": "Reduce conveyor speed by 7% to lower thermal load",
            "expected_risk_reduction": 0.30,
            "estimated_downtime_minutes": 0,
            "estimated_cost": 340,
        },
    ],
    "ambient_humidity": [
        {
            "action_type": "check_environmental_controls",
            "action_description": "Inspect facility humidity control systems",
            "expected_risk_reduction": 0.25,
            "estimated_downtime_minutes": 0,
            "estimated_cost": 50,
        },
    ],
}

def score_recommendation(rec: Dict) -> float:
    """
    Recommendation Score = Expected Risk Reduction - normalized(Downtime Cost) - normalized(Intervention Cost)
    """
    downtime_penalty = rec["estimated_downtime_minutes"] / 500.0
    cost_penalty = rec["estimated_cost"] / 2000.0
    return rec["expected_risk_reduction"] - downtime_penalty - cost_penalty

def generate_recommendations(
    root_causes: List[Dict],
    sensor_context: Optional[Dict] = None
) -> List[Dict]:
    """
    Given ranked root causes (from root_cause_ranker), generates candidate
    actions, applies safety constraints, and ranks by score.
    """
    sensor_context = sensor_context or {}
    safety_result = evaluate_safety_rules(sensor_context)
    blocked_actions = set(safety_result["blocked_actions"])

    candidates = []
    for cause in root_causes:
        factor = cause["factor_name"]
        actions = ACTION_CATALOG.get(factor, [])
        for action in actions:
            score = score_recommendation(action)
            is_blocked = action["action_type"] in blocked_actions

            candidates.append({
                **action,
                "related_factor": factor,
                "causal_confidence": cause["confidence"],
                "score": round(score, 4),
                "safety_status": "blocked" if is_blocked else "approved",
                "priority": "high" if score > 0.4 else "medium" if score > 0.15 else "low",
            })

    # Sort by score descending, but always keep blocked actions clearly marked (not hidden)
    candidates.sort(key=lambda x: x["score"], reverse=True)
    return candidates

def persist_recommendations(db: Session, incident_id: uuid.UUID, recommendations: List[Dict]) -> int:
    count = 0
    for rec in recommendations:
        db_rec = Recommendation(
            incident_id=incident_id,
            action_type=rec["action_type"],
            action_description=rec["action_description"],
            priority=rec["priority"],
            expected_benefit={"risk_reduction": rec["expected_risk_reduction"]},
            estimated_cost=rec["estimated_cost"],
            estimated_downtime_minutes=rec["estimated_downtime_minutes"],
            risk_score=rec["score"],
            safety_status=rec["safety_status"],
            explanation=f"Recommended based on root cause: {rec['related_factor']} "
                        f"(confidence: {rec['causal_confidence']})",
            status="pending"
        )
        db.add(db_rec)
        count += 1

    db.commit()
    return count