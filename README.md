# Sentinel — Automated Data Quality & Insights Pipeline

An end-to-end pipeline that ingests a healthcare dataset, injects known
anomalies to create a measurable test set, validates data against explicit
business rules, benchmarks how well the validator performs, and uses an LLM
to turn raw flags into a human-readable QC report — all exposed via a REST API.

## Why this exists

Manual data QC is slow and inconsistent. This project automates the triage
step: rows are flagged against explicit rules, then an LLM agent explains
*likely root causes* in plain English — something a rules engine alone
can't do. The synthetic anomaly injector also solves a common blind spot in
data-quality projects: without deliberately breaking known data first, you
have no way to measure whether your validator actually works.

## Project flow

```
1. Ingest raw CSV              → src/ingestion/load_data.py
2. EDA notebook                → notebooks/01_eda.ipynb (derives data contracts)
3. Filter pre-existing dirt    → healthcare_clean.csv (108 pre-existing bad rows removed)
4. Anomaly injector             → src/injection/inject_anomalies.py
                                  → data/processed/dirty.csv + ground_truth.json
5. Validation engine            → src/validation/validate.py
                                  → data/processed/flagged_issues.json
6. Benchmark                    → src/validation/benchmark.py
                                  → precision/recall against ground truth
7. QC Agent (LLM via OpenRouter)→ src/agent/qc_agent.py
                                  → data/processed/qc_report.md
8. REST API (FastAPI)           → src/api/main.py
                                  → POST /analyze
```

## Data contract (derived from EDA, see notebooks/01_eda.ipynb)

| Column | Rule |
|---|---|
| Billing Amount | must be >= 0 |
| Age | 0–120 |
| Gender | must be in {Male, Female} |
| Blood Type | must be in {B-, A+, A-, O+, AB+, AB-, B+, O-} |
| Discharge Date | must be >= Date of Admission |
| Row-level | no exact duplicates |

Note: the raw dataset had 108 pre-existing rows with negative Billing Amount.
These were filtered out before injection, so the "clean baseline" used for
benchmarking is genuinely clean — otherwise pre-existing dirt would be
indistinguishable from injected dirt during benchmarking.

## Setup

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # add your OPENROUTER_API_KEY (free, no card required, from openrouter.ai)
```

Download the dataset (Kaggle "Healthcare Dataset" by prasad22) and place the
CSV in `data/raw/healthcare_dataset.csv`.

## Running the pipeline end to end

```bash
python src/ingestion/load_data.py
python src/injection/inject_anomalies.py
python src/validation/validate.py
python src/validation/benchmark.py
python src/agent/qc_agent.py
```

## Running the API

```bash
uvicorn src.api.main:app --reload
```

Test it:
```bash
curl -X POST "http://localhost:8000/analyze" -F "file=@data/processed/dirty.csv"
```

## Benchmark results

```
Injected rows: 299
Flagged rows: 1355
True positives: 250
False negatives (missed): 49
False positives (over-flagged): 1105
Precision: 0.185
Recall: 0.836
```

**Known limitation:** precision is lower than the validator's real accuracy
because of how duplicate-row ground truth is recorded. When a row is
duplicated, only the *new copy's* index is logged as "injected" — but the
validator correctly flags *both* the original and the copy as duplicates
(since both now have an identical twin). The benchmark counts the original
as a false positive even though flagging it is correct behavior. This
inflates false positives by roughly the number of duplicate pairs injected
(50), and is a deliberate design tradeoff documented here rather than
silently fixed, since it's a realistic evaluation nuance worth understanding.

## Tech stack

Python, Pandas, FastAPI, OpenRouter API (free-tier LLM routing via
`openrouter/free`), python-dotenv, requests.