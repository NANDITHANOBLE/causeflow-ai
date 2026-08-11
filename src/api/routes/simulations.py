from typing import List, Optional
from fastapi import APIRouter
from pydantic import BaseModel
from src.models.causal.counterfactual_engine import simulate_counterfactual

router = APIRouter(prefix="/api/v1/simulations", tags=["simulations"])

class Intervention(BaseModel):
    variable: str
    value: float

class CounterfactualRequest(BaseModel):
    incident_id: Optional[str] = None
    interventions: List[Intervention]
    horizon_minutes: int = 120

@router.post("/counterfactual")
def run_counterfactual_simulation(request: CounterfactualRequest):
    interventions_dicts = [i.model_dump() for i in request.interventions]
    result = simulate_counterfactual(interventions_dicts, request.horizon_minutes)

    if request.incident_id:
        result["incident_id"] = request.incident_id

    return result