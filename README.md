# CauseFlow AI

**An end-to-end AI platform for smart manufacturing that detects equipment anomalies, diagnoses root causes using causal reasoning, forecasts failure risk, and recommends safety-constrained actions.**

Built as a complete Machine Learning Engineering portfolio project, covering the entire lifecycle from synthetic data generation and model development to deployment through a production-style REST API.

---

## 📖 Project Overview

CauseFlow AI simulates a real manufacturing production line and provides an intelligent monitoring and decision-support pipeline that:

1. **Detects** anomalous sensor behavior using an Isolation Forest model.
2. **Groups** related anomalies into actionable incidents.
3. **Diagnoses** likely root causes using a causal graph.
4. **Forecasts** the probability of equipment failure within the next 24 hours using XGBoost.
5. **Recommends** safety-constrained corrective actions based on cost-benefit analysis.

Every stage is validated against known ground truth. The synthetic data generator injects labeled failure scenarios such as:

- Bearing Wear
- Cooling Efficiency Drop

This allows objective evaluation of the entire pipeline against the true underlying cause.

---

# 🚀 Key Features

### 🔍 Anomaly Detection
- Isolation Forest-based anomaly detection
- Seasonal detrending for cyclical sensor data
- Rolling statistical feature engineering

### 🚨 Incident Management
- Automatic grouping of related anomalies
- Incident severity scoring
- Auto-generated incident identifiers

### 🧠 Root Cause Analysis
- NetworkX-based causal graph
- Explainable scoring methodology
- Transparent root-cause ranking

### 📈 Failure Forecasting
- XGBoost prediction model
- 24-hour failure probability estimation
- Predictive maintenance support

### 🛡️ Safety-Constrained Recommendations
- Rule-based safety evaluation
- Cost-benefit ranking
- Human-in-the-loop decision making

### 📊 Experiment Tracking
- MLflow integration
- Reproducible model training
- Performance monitoring

### ⚡ REST API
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
PostgreSQL / TimescaleDB
(Neon Cloud)
            │
            ▼
Feature Engineering
(Rolling Statistics + Seasonal Detrending)
            │
            ▼

┌─────────────────────┬─────────────────────┬─────────────────────┐
│ Anomaly Detection   │ Root Cause Engine   │ Failure Forecasting │
│ Isolation Forest    │ Causal Graph        │ XGBoost             │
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

FastAPI REST API
(Swagger Documentation)
```

---

# 🛠️ Technology Stack

| Layer | Technology |
|---------|------------|
| API | FastAPI, Uvicorn |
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
│   │   └── FastAPI routes
│   │
│   ├── common/
│   │   ├── config
│   │   ├── database
│   │   ├── models
│   │   └── schemas
│   │
│   ├── features/
│   │   └── Feature Engineering
│   │
│   ├── models/
│   │   ├── anomaly/
│   │   ├── causal/
│   │   └── forecasting/
│   │
│   ├── rules/
│   │   └── Safety Engine
│   │
│   ├── services/
│   │   └── Business Logic
│   │
│   └── simulation/
│       └── Synthetic Data Generator
│
├── data/
│   └── synthetic/
│
├── scripts/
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
- Neon Database Account (Free Tier)

Neon: https://neon.tech

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/your-username/causeflow-ai.git

cd causeflow-ai
```

### 2. Create Virtual Environment

**Windows**

```bash
python -m venv venv

venv\Scripts\activate
```

**Linux / macOS**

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

### 9. Run API

```bash
uvicorn src.api.main:app --reload
```

Open:

```text
http://127.0.0.1:8000/docs
```

---

# 📊 Model Results

## Anomaly Detection (Isolation Forest)

| Metric | Value |
|----------|----------|
| Precision | 0.698 |
| Recall | 0.774 |

### Engineering Challenge

The synthetic sensor dataset contains strong daily sinusoidal patterns.

A naive z-score approach incorrectly classified normal cyclical behavior as anomalies.

This was solved using:

- Seasonal Detrending
- 24-hour differencing
- Long-window rolling baselines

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

Example Result:

```text
Incident: Bearing Wear Scenario

Top Ranked Root Cause:
bearing_wear

Confidence Score:
0.537
```

Correctly identified the injected failure mechanism among multiple candidate causes.

---

# 🔌 API Highlights

| Endpoint | Description |
|-----------|-------------|
| POST `/api/v1/anomalies/analyze` | Analyze telemetry for anomalies |
| POST `/api/v1/incidents/group-anomalies` | Group anomalies into incidents |
| POST `/api/v1/incidents/{id}/root-cause-analysis` | Root cause investigation |
| POST `/api/v1/assets/{id}/forecast` | Failure probability prediction |
| GET `/api/v1/incidents/{id}/recommendations` | Safety-based recommendations |

Interactive documentation:

```text
/docs
```

---

# 🛡️ Safety Design Principle

CauseFlow AI only **recommends** actions.

It never directly controls machinery.

All recommendations pass through:

```text
src/rules/safety_engine.py
```

This ensures unsafe actions are blocked regardless of ML model output.

Example:

❌ Increase Motor RPM at Critical Temperature

✅ Schedule Inspection

✅ Reduce Operational Load

✅ Perform Planned Maintenance

---

# 📜 License

MIT License.

