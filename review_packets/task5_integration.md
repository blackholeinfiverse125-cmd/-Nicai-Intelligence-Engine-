# NICAI — Task 5 Integration (Sanskar Pandey)

---

## 1. ENTRY POINT

Main execution files:

- `main.py` → API layer (FastAPI endpoints)
- `dashboard.py` → UI rendering + action handling
- `run_demo_full.py` → End-to-end execution script

Core integration:

- `integration_adapter.py` → connects NICAI → Sanskar Engine
- `validator.py` → input validation layer
- `error_handler.py` → failure-safe responses

---

## 2. CORE FLOW (MAX 3 FILES)

### 1. main.py
Flow:
- Receives input via `/nicai/evaluate`
- Calls `validate_signal()`
- Passes valid data to `run_engine()`
- Returns structured output

---

### 2. integration_adapter.py
Flow:
- Converts NICAI signal → engine input
- Calls `SanskarEngine.process()`
- Returns mapped output:
  - risk_level
  - anomaly_type
  - explanation
  - recommendation_signal

---

### 3. dashboard.py
Flow:
- Loads dataset
- Converts to signals
- Runs validation + engine
- Displays results in UI
- Sends actions → `/action`
- Logs decisions

---

## 3. LIVE FLOW (REAL OUTPUT)

Sample API Output:

```json
{
  "signal_id": "S_2",
  "risk_level": "HIGH",
  "anomaly_type": "severe_environmental_risk",
  "explanation": "High pollution and temperature detected",
  "recommendation_signal": "eligible_for_escalation"
}