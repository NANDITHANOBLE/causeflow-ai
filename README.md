# CauseFlow AI

**An end-to-end AI platform for sma** manufacturing that detects equip**nt anomalies, diagnoses root caus** using causal reasoning, forecasts failure risk, recommends safety-constrained actions, and simulates what-if scenarios.**

Built as a complete Machine Learning Engineering portfolio project, covering the entire lifecycle from synthetic data generation and model development to a production-style REST API and interactive dashboard.

---

# 📖 Project Overview

CauseFlow AI simulates a real manufacturing production line and provides an intelligent monitoring and decision-support pipeline that:

1. Detects anomalous sensor behavior using an Isolation Forest model.
2. Groups related anomalies into actionable incidents.
3. Diagnoses likely root causes using a causal graph.
4. Forecasts the probability of equipment failure within the next 24 hours using XGBoost.
5. Recommends safety-constrained corrective actions based on cost-benefit analysis.
6. Simulates counterfactual what-if scenarios to explore operational tradeoffs before committing to a change.

Every stage is validated against known ground truth. The synthetic data generator injects labeled failure scenarios such as Bearing Wear and Cooling Efficiency Drop, allowing objective evaluation of the entire pipeline against the true underlying cause.

---

# 🚀 Key Features

## 🔍 Anomaly Detection

- Isolation Forest-based anomaly detection
- Seasonal detrending for cyclical sensor data
- Rolling statistical feature engineering

## 🚨 Incident Management

- Automatic grouping of related anomalies
- Incident severity scoring
- Auto-generated incident identifiers

## 🧠 Root Cause Analysis

- NetworkX-based causal graph
- Explainable scoring methodology
- Transparent root-cause ranking

## 📈 Failure Forecasting

- XGBoost prediction model
- 24-hour failure probability estimation
- Predictive maintenance support

## 🛡️ Safety-Constrained Recommendations

- Rule-based safety evaluation
- Cost-benefit ranking
- Human-in-the-loop decision making

## 🎛️ Counterfactual Simulation

- Interactive what-if scenario testing
- Explicit, documented sensitivity coefficients
- Real-time tradeoff visualization (cost, downtime, risk)

## 📊 Interactive Dashboard

- Streamlit-based Operations Command Center
- Incident investigation with root-cause and recommendation views
- Live counterfactual simulator with sliders

## 📊 Experiment Tracking

- MLflow integration
- Reproducible model training
- Performance monitoring

## ⚡ REST API

- FastAPI backend
- Swagger/OpenAPI documentation
- Production-style API architecture

---

# 🏗️ System Architecture

```text
Synthetic Sensor Data Generator
            │
            ▼
Digital Twin + Incident Injector
(Ground Truth Failure Scenarios)
            │
            ▼
PostgreSQL / TimescaleDB (Neon Cloud)
            │
            ▼
Feature Engineering
(Rolling Statistics + Seasonal Detrending)
            │
            ▼

┌─────────────────────┬─────────────────────┬─────────────────────┐
│  Anomaly Detection  │  Root Cause Engine  │  Failure Forecast   │
│  Isolation Forest   │   Causal Graph      │      XGBoost        │
└─────────────────────┴─────────────────────┴─────────────────────┘
            │
            ▼
Incident Management
(Grouping + Severity + Lifecycle)
            │
            ▼
Safety Engine + Recommendation Service
(Cost-Benefit Ranking)
            │
            ▼
Counterfactual Simulation Engine
(What-If Scenario Analysis)
            │
            ▼

FastAPI REST API ──────────────► Streamlit Dashboard
(Swagger Documentation)         (Operations Command Center,
                                 Incident Detail,
                                 Counterfactual Simulator)
```

---

# 🛠️ Technology Stack

| Layer | Technology |
|---------|------------|
| API | FastAPI, Uvicorn |
| Dashboard | Streamlit |
| Database | PostgreSQL, TimescaleDB (Neon Cloud) |
| ORM & Validation | SQLAlchemy, Pydantic |
| Anomaly Detection | scikit-learn (Isolation Forest) |
| Forecasting | XGBoost |
| Causal Reasoning | NetworkX |
| Experiment Tracking | MLflow |
| Data Processing | pandas, NumPy |

---

# 📂 Project Structure

```text
causeflow-ai/
│
├── src/
│   ├── api/
│   │   ├── main.py
│   │   └── routes/
│   │       ├── health.py
│   │       ├── assets.py
│   │       ├── sensors.py
│   │       ├── telemetry.py
│   │       ├── anomalies.py
│   │       ├── incidents.py
│   │       ├── forecast.py
│   │       └── simulations.py
│   │
│   ├── common/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   ├── features/
│   │   └── rolling_features.py
│   │
│   ├── models/
│   │   ├── anomaly/
│   │   │   ├── isolation_forest.py
│   │   │   └── train.py
│   │   │
│   │   ├── causal/
│   │   │   ├── graph_builder.py
│   │   │   ├── root_cause_ranker.py
│   │   │   └── counterfactual_engine.py
│   │   │
│   │   └── forecasting/
│   │       ├── failure_risk_model.py
│   │       └── train.py
│   │
│   ├── rules/
│   │   └── safety_engine.py
│   │
│   ├── services/
│   │   ├── anomaly_service.py
│   │   ├── incident_service.py
│   │   ├── forecast_service.py
│   │   └── recommendation_service.py
│   │
│   └── simulation/
│       ├── sensor_generator.py
│       └── incident_injector.py
│
├── dashboard/
│   ├── app.py
│   └── pages/
│       ├── 1_Incident_Detail.py
│       └── 2_Counterfactual_Simulator.py
│
├── data/
│   └── synthetic/
│
├── scripts/
│   ├── generate_synthetic_data.py
│   └── backfill_features.py
│
├── infra/
│   └── postgres/
│       └── init.sql
│
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

# ⚙️ Getting Started

## Prerequisites

- Python 3.11+
- PostgreSQL Database
- Neon Database Account (Free Tier) – https://neon.tech

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/causeflow-ai.git
cd causeflow-ai
```

### 2. Create Virtual Environment

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

#### Linux / macOS

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env`:

```env
DATABASE_URL=postgresql://username:password@host/database
```

### 5. Create Database Schema

Run:

```sql
infra/postgres/init.sql
```

against your PostgreSQL instance.

### 6. Generate Synthetic Data

```bash
python -m scripts.generate_synthetic_data
```

### 7. Backfill Features

```bash
python -m scripts.backfill_features
```

### 8. Train Models

```bash
python -m src.models.anomaly.train

python -m src.models.forecasting.train
```

### 9. Run the API

```bash
uvicorn src.api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

### 10. Run the Dashboard

In a separate terminal:

```bash
streamlit run dashboard/app.py
```

Open:

```text
http://localhost:8501
```

### 11. (Optional) View Experiment Tracking

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

Open:

```text
http://127.0.0.1:5000
```

---

# 📊 Model Results

## Anomaly Detection (Isolation Forest)

| Metric | Value |
|----------|----------|
| Precision | 0.698 |
| Recall | 0.774 |

### Engineering Challenge

The synthetic sensor dataset contains strong daily sinusoidal patterns. A naive z-score approach incorrectly classified normal cyclical behavior as anomalies.

Solution:

- Seasonal Detrending
- 24-hour Differencing
- Long-window Rolling Baselines

---

## Failure Forecasting (XGBoost)

| Metric | Value |
|----------|----------|
| AUROC | 0.805 |
| Precision @ 0.5 | 0.214 |
| Recall @ 0.5 | 0.533 |

---

## Root Cause Analysis

Validated against synthetic ground truth.

**Example Result**

```text
Incident: Bearing Wear Scenario
Top Ranked Root Cause: bearing_wear
Confidence Score: 0.537
```

Correctly identified the injected failure mechanism among multiple candidate causes.

---

## Counterfactual Simulation

Validated against blueprint reference example.

**Example Result**

```text
Scenario: Reduce conveyor speed by 10%
Expected Defect Rate Reduction: 53.6%
```

Consistent in magnitude with blueprint's reference example (~39% reduction for a similar scenario).

---

# 🔌 API Highlights

| Endpoint | Description |
|-----------|-------------|
| POST `/api/v1/anomalies/analyze` | Analyze telemetry for anomalies |
| POST `/api/v1/incidents/group-anomalies` | Group anomalies into incidents |
| POST `/api/v1/incidents/{id}/root-cause-analysis` | Root cause investigation |
| POST `/api/v1/assets/{id}/forecast` | Failure probability prediction |
| GET `/api/v1/incidents/{id}/recommendations` | Safety-based recommendations |
| POST `/api/v1/simulations/counterfactual` | What-if scenario simulation |

Interactive API documentation is available at:

```text
/docs
```

---

# 📊 Dashboard

The Streamlit dashboard provides a visual interface on top of the API:

- **Operations Command Center** – Asset and incident overview with key metrics
- **Incident Detail** – Investigate root causes and recommendations for any incident
- **Counterfactual Simulator** – Interactive sliders to test operational changes and view predicted impacts in real time

---

# 🛡️ Safety Design Principle

CauseFlow AI only recommends actions. It never directly controls machinery.

All recommendations pass through:

```text
src/rules/safety_engine.py
```

Unsafe actions are blocked regardless of ML model output.

### Example

- ❌ Increase Motor RPM at Critical Temperature
- ✅ Schedule Inspection
- ✅ Reduce Operational Load
- ✅ Perform Planned Maintenance

---

# 📜 License

MIT License.