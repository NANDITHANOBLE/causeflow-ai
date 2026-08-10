import uuid
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from src.common.models import Anomaly, Incident, IncidentAnomaly, Asset

def generate_incident_code(db: Session) -> str:
    year = datetime.utcnow().year
    count = db.query(Incident).count() + 1
    return f"INC-{year}-{count:05d}"

def get_open_ungrouped_anomalies(db: Session, asset_id: uuid.UUID):
    """
    Finds open anomalies for an asset that are not yet linked to any incident.
    """
    linked_anomaly_ids = db.query(IncidentAnomaly.anomaly_id).subquery()

    anomalies = (
        db.query(Anomaly)
        .filter(Anomaly.asset_id == asset_id)
        .filter(Anomaly.status == "open")
        .filter(~Anomaly.anomaly_id.in_(linked_anomaly_ids))
        .order_by(Anomaly.detected_at.asc())
        .all()
    )
    return anomalies

def group_anomalies_into_incidents(db: Session, asset_id: uuid.UUID, time_gap_minutes: int = 60):
    """
    Groups temporally-close open anomalies for an asset into incidents.
    If anomalies are within `time_gap_minutes` of each other, they belong
    to the same incident. Otherwise, a new incident is created.
    """
    anomalies = get_open_ungrouped_anomalies(db, asset_id)
    if not anomalies:
        return []

    asset = db.query(Asset).filter(Asset.asset_id == asset_id).first()
    asset_name = asset.asset_name if asset else "Unknown Asset"

    created_incidents = []
    current_group = [anomalies[0]]

    def flush_group(group):
        max_score = max(float(a.anomaly_score) for a in group)
        severity = "critical" if max_score > 0.9 else "high" if max_score > 0.7 else "medium"

        incident = Incident(
            incident_code=generate_incident_code(db),
            primary_asset_id=asset_id,
            title=f"Anomaly cluster detected on {asset_name}",
            description=f"{len(group)} related anomaly event(s) detected between "
                         f"{group[0].detected_at} and {group[-1].detected_at}.",
            severity=severity,
            status="open",
            started_at=group[0].detected_at,
        )
        db.add(incident)
        db.commit()
        db.refresh(incident)

        for a in group:
            db.add(IncidentAnomaly(incident_id=incident.incident_id, anomaly_id=a.anomaly_id))
        db.commit()

        return incident

    for prev, curr in zip(anomalies, anomalies[1:]):
        gap = curr.detected_at - prev.detected_at
        if gap <= timedelta(minutes=time_gap_minutes):
            current_group.append(curr)
        else:
            created_incidents.append(flush_group(current_group))
            current_group = [curr]

    created_incidents.append(flush_group(current_group))

    return created_incidents