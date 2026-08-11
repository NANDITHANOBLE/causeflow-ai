from fastapi import FastAPI
from src.api.routes import health, assets, sensors, telemetry, anomalies, incidents, forecast, simulations

app = FastAPI(
    title="CauseFlow AI",
    description="AI platform for smart manufacturing anomaly detection, root-cause analysis, and safe recommendations",
    version="1.0.0"
)

app.include_router(health.router)
app.include_router(assets.router)
app.include_router(sensors.router)
app.include_router(telemetry.router)
app.include_router(anomalies.router)
app.include_router(incidents.router)
app.include_router(forecast.router)
app.include_router(simulations.router)

@app.get("/")
def root():
    return {"message": "Welcome to CauseFlow AI"}