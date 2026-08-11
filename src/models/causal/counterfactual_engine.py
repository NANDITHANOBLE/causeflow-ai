from typing import Dict, List

# Domain-knowledge based sensitivity coefficients, expressing how much each
# intervention is expected to shift key outcomes. These approximate
# relationships from the blueprint's causal graph:
#   conveyor_speed -> production_quality_drop (defect_rate)
#   cooling_flow -> cooling_efficiency_drop -> motor_temperature -> failure_risk

INTERVENTION_EFFECTS = {
    "conveyor_speed_percent": {
        "defect_rate_sensitivity": 0.0045,   # positive: lower speed (negative delta) -> lower defect rate
        "production_output_sensitivity": 0.01,
    },
    "cooling_flow_l_min": {
        "temperature_sensitivity": -0.15,     # each unit increase in flow reduces temp (°C)
        "failure_risk_sensitivity": -0.008,   # each unit increase in flow reduces failure risk
    },
}

BASELINE_DEFECT_RATE = 0.084
BASELINE_CONVEYOR_SPEED = 100.0
BASELINE_COOLING_FLOW = 35.0
BASELINE_FAILURE_PROBABILITY = 0.10
BASELINE_TEMPERATURE = 65.0

COST_PER_HOUR_SPEED_REDUCTION = 18.5  # $ per % speed reduction
COST_PER_UNIT_COOLING_INCREASE = 4.0   # $ per unit flow increase

def simulate_counterfactual(interventions: List[Dict], horizon_minutes: int = 120) -> Dict:
    """
    Simulates the effect of proposed interventions using explicit,
    documented sensitivity relationships (Level 1: rule + model simulation,
    per project blueprint). Each intervention is a dict like:
        {"variable": "conveyor_speed_percent", "value": 90}
    """
    current_defect_rate = BASELINE_DEFECT_RATE
    expected_defect_rate = BASELINE_DEFECT_RATE
    current_temperature = BASELINE_TEMPERATURE
    expected_temperature = BASELINE_TEMPERATURE
    current_failure_probability = BASELINE_FAILURE_PROBABILITY
    expected_failure_probability = BASELINE_FAILURE_PROBABILITY

    production_output_reduction = 0.0
    estimated_cost_per_hour = 0.0

    applied_interventions = []

    for intervention in interventions:
        variable = intervention.get("variable")
        proposed_value = intervention.get("value")

        if variable == "conveyor_speed_percent":
            delta = proposed_value - BASELINE_CONVEYOR_SPEED
            effects = INTERVENTION_EFFECTS[variable]

            expected_defect_rate += delta * effects["defect_rate_sensitivity"]
            production_output_reduction += abs(delta) * effects["production_output_sensitivity"] if delta < 0 else 0
            if delta < 0:
                estimated_cost_per_hour += abs(delta) * COST_PER_HOUR_SPEED_REDUCTION

            applied_interventions.append({
                "variable": variable,
                "current_value": BASELINE_CONVEYOR_SPEED,
                "proposed_value": proposed_value
            })

        elif variable == "cooling_flow_l_min":
            delta = proposed_value - BASELINE_COOLING_FLOW
            effects = INTERVENTION_EFFECTS[variable]

            expected_temperature += delta * effects["temperature_sensitivity"]
            expected_failure_probability += delta * effects["failure_risk_sensitivity"]
            if delta > 0:
                estimated_cost_per_hour += delta * COST_PER_UNIT_COOLING_INCREASE

            applied_interventions.append({
                "variable": variable,
                "current_value": BASELINE_COOLING_FLOW,
                "proposed_value": proposed_value
            })

    expected_defect_rate = max(0.0, expected_defect_rate)
    expected_failure_probability = max(0.0, min(1.0, expected_failure_probability))

    relative_defect_reduction = (
        (current_defect_rate - expected_defect_rate) / current_defect_rate
        if current_defect_rate > 0 else 0
    )

    return {
        "interventions": applied_interventions,
        "horizon_minutes": horizon_minutes,
        "predicted_effect": {
            "current_defect_rate": round(current_defect_rate, 4),
            "expected_defect_rate": round(expected_defect_rate, 4),
            "relative_defect_reduction": round(relative_defect_reduction, 4),
            "current_temperature_celsius": round(current_temperature, 2),
            "expected_temperature_celsius": round(expected_temperature, 2),
            "current_failure_probability": round(current_failure_probability, 4),
            "expected_failure_probability": round(expected_failure_probability, 4),
        },
        "tradeoffs": {
            "production_output_reduction_pct": round(production_output_reduction, 4),
            "estimated_cost_per_hour": round(estimated_cost_per_hour, 2),
        },
        "confidence": 0.73,  # placeholder, reflects Level 1 rule-based approach transparency
        "methodology_note": (
            "This simulation uses explicit, documented domain-knowledge sensitivity "
            "coefficients (Level 1: rule + model simulation approach per project design), "
            "not a learned structural causal model. Coefficients approximate known "
            "engineering relationships and should be validated against real operational "
            "data before production use."
        )
    }