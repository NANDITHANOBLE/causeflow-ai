import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from src.common.database import get_db
from src.common.models import Incident
from src.common.schemas import IncidentResponse, IncidentUpdate
from src.services.incident_service import group_anomalies_into_incidents

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])

class GroupAnomaliesRequest(BaseModel):
    asset_id: uuid.UUID
    time_gap_minutes: int = 60

@router.post("/group-anomalies", response_model=List[IncidentResponse])
def group_anomalies(request: GroupAnomaliesRequest, db: Session = Depends(get_db)):
    incidents = group_anomalies_into_incidents(db, request.asset_id, request.time_gap_minutes)
    return incidents

@router.get("/", response_model=List[IncidentResponse])
def list_incidents(
    status: Optional[str] = None,
    severity: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Incident)
    if status:
        query = query.filter(Incident.status == status)
    if severity:
        query = query.filter(Incident.severity == severity)
    return query.order_by(Incident.created_at.desc()).all()

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: uuid.UUID, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(incident_id: uuid.UUID, update: IncidentUpdate, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.incident_id == incident_id).first()
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")

    if update.status:
        incident.status = update.status
        if update.status == "resolved":
            from datetime import datetime
            incident.resolved_at = datetime.utcnow()

    db.commit()
    db.refresh(incident)
    return incident