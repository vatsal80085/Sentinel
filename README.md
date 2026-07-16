# Sentinel — Automated Data Quality & Insights Pipeline

An end-to-end pipeline that ingests a dataset, validates it against a rules
engine, and uses an LLM agent to triage flagged anomalies into a human-readable
QC report — exposed via a REST API.

## Why this exists

Manual data QC is slow and inconsistent. This project automates the triage
step: instead of a human scanning for bad rows, the pipeline flags them
against explicit rules, then an LLM agent explains *likely root causes* in
plain English — something a rules engine alone can't do.

## Project flow

```
1. Ingest raw CSV           → data/raw/
2. EDA notebook             → defines data contracts (rules)
3. Anomaly injector         → data/processed/dirty.csv + ground_truth.json
4. Validation engine        → data/processed/flagged_issues.json
5. Benchmark script         → precision/recall against ground truth
6. QC Agent (LLM)           → data/processed/qc_report.md
7. API layer (FastAPI)      → POST /analyze
```

## Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # then add your ANTHROPIC_API_KEY
```

Download the dataset (Kaggle "Healthcare Dataset" by prasad22, or your chosen
source) and place the CSV in `data/raw/`.

## Running the pipeline end to end

```bash
python -m src.ingestion.load_data
python -m src.injection.inject_anomalies
python -m src.validation.validate
python -m src.validation.benchmark
python -m src.agent.qc_agent
```

## Running the API

```bash
uvicorn src.api.main:app --reload
```

Then POST a CSV to `http://localhost:8000/analyze`.

## Benchmark results

_Fill in after running `benchmark.py` — this is your real, defensible metric._

```
Precision: 0.xx
Recall:    0.xx
F1 score:  0.xx
```

## Tech stack

Python, Pandas, FastAPI, Gemini API, scikit-learn (optional
extension for anomaly scoring).
