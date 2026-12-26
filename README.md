# AI-Assisted Supply Chain Logistics Risk Monitoring
# and Incident Investigation System

## Project Overview

A decision-support application for historical logistics
risk monitoring, machine learning, multi-source data
analysis and evidence-based incident investigation.

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- SQLite
- FastAPI
- React
- Vite
- Recharts

## Data Sources

| Dataset | Records |
|---|---:|
| Dynamic Supply Chain | 32,065 |
| DataCo Supply Chain | 180,519 |
| DT-CARGO | 101,826 |
| Cold Chain | 180,687 |
| DPF Operational Data | 766 |
| Total | 495,863 |

Independent datasets retain their source identities.
Unverified cross-source relationships are not created.

## Machine Learning

Selected model: Decision Tree

- Training records: 132,175
- Validation records: 28,211
- Independent test records: 12,379
- Classification threshold: 0.50

Chronological dataset splitting was applied to avoid
order overlap between training, validation and test data.

Target-derived and post-outcome features were excluded
from the prediction model.

## Independent Test Results

| Metric | Result |
|---|---:|
| Accuracy | 72.49% |
| Precision | 89.49% |
| Recall | 58.82% |
| F1 Score | 70.98% |
| ROC-AUC | 0.7742 |
| Balanced Accuracy | 74.79% |

## Implemented Features

- Multi-source database integration
- Data quality validation
- Historical logistics risk analysis
- Interactive dashboard charts
- Paginated dataset explorer
- Delivery-delay predictions
- Evidence-based incident investigation
- Model performance visualization
- Automated backend integration tests

## Running the Application

Open the main project folder in VS Code.

### Terminal 1: Backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Terminal 2: Frontend

```powershell
cd frontend
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

### Application Address

http://127.0.0.1:5173/

### API Documentation

http://127.0.0.1:8000/docs

## Testing

With FastAPI running, execute from the project root:

```powershell
.\.venv\Scripts\python.exe 19_test_mvp.py
```

For frontend build and lint testing:

```powershell
cd frontend
npm.cmd run build
npm.cmd run lint
```

## Limitations

- Current datasets represent historical observations.
- Independent data sources do not necessarily describe
  the same vehicle or shipment.
- Machine-learning predictions are not guarantees.
- Incident explanations are currently rule-based.
- Exact incident causes require supporting evidence.
- Live vehicle tracking is not currently implemented.
- Cold-chain readings represent research refrigerators,
  not live refrigerated truck sensors.

## Future Enhancements

- LLM-powered investigation assistant
- Controlled AI tool calling
- Simulated operational scenarios
- Connected shipment and vehicle records
- GPS visualization and route monitoring
- Weather and traffic integration
- Cloud deployment