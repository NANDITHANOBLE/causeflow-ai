from typing import List, Dict

# Explicit safety rules as defined in the project blueprint.
# Each rule defines a condition, actions that are blocked if the condition
# is true, and actions that become required.
SAFETY_RULES = [
    {
        "rule_id": "temperature_critical",
        "condition": lambda ctx: ctx.get("motor_temperature_celsius", 0) >= 95,
        "blocked_actions": ["increase_motor_rpm", "increase_conveyor_speed"],
        "required_actions": ["emergency_inspection", "notify_supervisor"],
    },
    {
        "rule_id": "vibration_critical",
        "condition": lambda ctx: ctx.get("vibration_rms_mm_s", 0) >= 12,
        "blocked_actions": ["continue_operation_without_review"],
        "required_actions": ["schedule_immediate_inspection"],
    },
    {
        "rule_id": "sensor_unreliable",
        "condition": lambda ctx: ctx.get("sensor_quality_flag") == "invalid",
        "blocked_actions": ["autonomous_recommendation"],
        "required_actions": ["request_sensor_validation"],
    },
]

def evaluate_safety_rules(context: Dict) -> Dict[str, List[str]]:
    """
    Evaluates all safety rules against the given context (current sensor
    readings/state) and returns which actions are blocked and which are
    required, along with which rules triggered.
    """
    blocked = set()
    required = set()
    triggered_rules = []

    for rule in SAFETY_RULES:
        try:
            if rule["condition"](context):
                blocked.update(rule["blocked_actions"])
                required.update(rule["required_actions"])
                triggered_rules.append(rule["rule_id"])
        except Exception:
            continue

    return {
        "blocked_actions": list(blocked),
        "required_actions": list(required),
        "triggered_rules": triggered_rules,
    }

def is_action_safe(action: str, context: Dict) -> bool:
    """
    Convenience check: is this specific action currently blocked by any
    safety rule given the context?
    """
    result = evaluate_safety_rules(context)
    return action not in result["blocked_actions"]