# Agent Graph & Data Flow

```mermaid
flowchart LR
    User["User / Orchestrator"]
    Planner[Planner Agent]
    Data[Data Agent]
    Insight[Insight Agent]
    Evaluator[Evaluator Agent]
    Creative[Creative Improvement Generator]
    Store[(Storage: JSON, Logs)]
    Human["Human Review (optional)"]

    User --> Planner
    Planner --> Data
    Data --> Insight
    Insight --> Evaluator
    Evaluator --> Planner
    Evaluator --> Creative
    Creative --> Store
    Planner --> Store
    Evaluator --> Store
    Store --> Human
```

## Overview
This document describes the roles, data flows, and retry/validation loop for the Agentic Marketing Analyst system.

### Agents & Roles
- **Planner Agent**
  - Input: user query (e.g., "Diagnose ROAS drop")
  - Output: ordered plan of subtasks (slices, aggregations, metrics)
  - Responsibility: orchestrate scope, confidence thresholds, retry rules.
- **Data Agent**
  - Input: plan
  - Output: aggregated summaries, sample rows, flags for sparsity
  - Responsibility: load CSV, compute time series, creative-level aggregates, audience cohorts
- **Insight Agent**
  - Input: data summaries + plan
  - Output: hypotheses (structured), supporting metrics, suggested tests
  - Responsibility: propose candidate causes (creative fatigue, audience saturation, bid changes)
- **Evaluator Agent**
  - Input: hypotheses + data
  - Output: statistical test results, decisions (confirmed/rejected/inconclusive), overall_confidence
  - Responsibility: validate hypotheses quantitatively (z-tests, chi-square, regression)
- **Creative Improvement Generator**
  - Input: flagged campaigns (low CTR/ROAS) + creative messages
  - Output: new creative variants with source_inspiration, transformations, test_priority, and testing plan

### Planner–Evaluator Loop (Reflection)
- Evaluator returns `overall_confidence` for hypotheses.
- If confidence < threshold (default 0.6), Planner decides retry action:
  - expand date window, aggregate to weekly, merge low-volume audiences, or ask for new segmentation.
- Retry loop limited to 2 automatic rounds; then escalate to Human Review.

### Traceability & Logging
- Each agent writes a JSON trace to `logs/` including input, output, confidence, and runtime.
- All hypothesis outputs reference dataset slices (dates, campaigns, creative IDs).

---

## Quick start (how to run)
1. Place dataset in `data/raw/facebook_ads_synthetic.csv`.
2. `python run.py "Analyze ROAS drop"`
3. Outputs: `insights.json`, `creatives.json`, `report.md`, and traces in `logs/`.
