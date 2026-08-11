import uuid
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.common.database import get_db
from src.services.forecast_service import forecast_failure_risk, persist_forecast

router = APIRouter(prefix="/api/v1/assets", tags=["forecast"])

class ForecastRequest(BaseModel):
    window_minutes: int = 5760

@router.post("/{asset_id}/forecast")
def forecast_asset(asset_id: uuid.UUID, request: ForecastRequest, db: Session = Depends(get_db)):
    result = forecast_failure_risk(db, asset_id, request.window_minutes)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    forecast_id = persist_forecast(db, asset_id, result)
    result["forecast_id"] = str(forecast_id)

    return result