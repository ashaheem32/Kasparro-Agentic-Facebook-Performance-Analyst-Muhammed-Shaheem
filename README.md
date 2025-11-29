# Kasparro — Agentic Facebook Performance Analyst

A self-directed multi-agent system that autonomously diagnoses Facebook Ads performance, identifies drivers behind ROAS fluctuations, and recommends new creative directions using quantitative signals and creative messaging data.

## Quick Start

```bash
# Check Python version
python3 -V  # should be >= 3.10

# Install dependencies
pip3 install -r requirements.txt

# Run analysis (multiple ways)
python3 app.py "Analyze ROAS drop"           # Recommended: Use app.py
python3 app.py                               # Interactive mode
python3 src/run.py "Analyze ROAS drop"       # Direct script

# Or use Makefile
make install
make run
```

## Data

- Place the full CSV at `data/raw/facebook_ads_synthetic.csv` (already included)
- Or use a small sample by setting `use_sample_data: true` in `config/config.yaml`
- See `data/README.md` for schema details and data requirements

**Required columns:** `date`, `campaign_name`, `adset_name`, `spend`, `impressions`, `clicks`, `ctr`, `purchases`, `revenue`, `roas`, `creative_type`, `creative_message`, `audience_type`, `platform`, `country`

## Config

Edit `config/config.yaml`:

```yaml
python_version: "3.10"
random_seed: 42
confidence_min: 0.6
use_sample_data: true
```

Configuration controls:
- **Data paths** - Switch between full and sample datasets
- **Thresholds** - Confidence minimums, retry limits, CTR/ROAS thresholds
- **Statistical parameters** - Alpha levels, minimum sample sizes
- **Logging** - Output format and verbosity

## Repo Map

```
agentic_marketing_system/
├── app.py                       # Main application entry point (RECOMMENDED)
├── src/
│   ├── agents/                 # All agent implementations
│   │   ├── planner_agent.py    # Query planning and retry logic
│   │   ├── data_agent.py       # Data loading and aggregation
│   │   ├── insight_agent.py    # Hypothesis generation
│   │   ├── evaluator_agent.py  # Statistical validation
│   │   └── creative_agent.py   # Creative improvement generator
│   ├── utils/                  # Utility functions
│   │   ├── logger.py           # Logging setup
│   │   ├── stats_utils.py      # Statistical test functions
│   │   ├── list_runs.py        # List past analysis runs
│   │   └── compare_runs.py     # Compare multiple runs
│   └── run.py                  # Core orchestration script
├── prompts/                     # Structured prompt templates
│   ├── planner_prompt.md
│   ├── data_prompt.md
│   ├── insight_prompt.md
│   ├── evaluator_prompt.md
│   └── creative_prompt.md
├── config/
│   └── config.yaml             # System configuration
├── reports/                     # Generated outputs (timestamped)
│   ├── 20251129_191228/        # Example run 1
│   ├── 20251129_191244/        # Example run 2
│   └── latest/                 # Symlink to most recent run
├── logs/                        # Execution traces (timestamped)
│   ├── 20251129_191228/
│   ├── 20251129_191244/
│   └── latest/
├── tests/                       # Test suite
│   └── test_evaluator.py       # Evaluator agent tests
├── data/
│   ├── raw/
│   │   └── facebook_ads_synthetic.csv
│   └── README.md               # Data schema documentation
├── schemas/                     # JSON schemas for validation
├── requirements.txt             # Pinned dependencies
├── Makefile                     # Build and run commands
├── agent_graph.md              # Architecture diagram
└── README.md                    # This file
```

## Run

### Using app.py (Recommended):
```bash
# Interactive mode with prompts
python3 app.py

# Direct query
python3 app.py "Analyze ROAS drop"

# List all past runs
python3 app.py --list

# Compare recent runs
python3 app.py --compare 5

# Show help
python3 app.py --help
```

### Using src/run.py directly:
```bash
python3 src/run.py "Analyze ROAS drop"
```

### Using Makefile:
```bash
make run                         # Default query
make run-query QUERY="Why is CTR declining?"  # Custom query
```

### Example Queries:
- `"Analyze ROAS drop"`
- `"Why is CTR declining?"`
- `"Optimize budget allocation"`
- `"Compare creative performance"`
- `"Identify audience targeting issues"`
- `"Test creative fatigue"`

## Outputs

### Timestamped Reports

By default, each run is saved in a timestamped subdirectory for historical tracking:

```
reports/
├── 20251129_191228/     # First run
│   ├── insights.json
│   ├── creatives.json
│   └── report.md
├── 20251129_191244/     # Second run
│   ├── insights.json
│   ├── creatives.json
│   └── report.md
└── latest -> 20251129_191244/  # Symlink to most recent run
```

**View all past runs:**
```bash
make list-runs
# Or: python3 src/utils/list_runs.py
```

**Access latest results:**
```bash
cat reports/latest/report.md
cat reports/latest/insights.json
```

**Disable timestamps** (use flat structure):
Set `use_timestamps: false` in `config/config.yaml`

### Output Files

Each run generates:

- **`insights.json`** - Structured hypotheses with evidence, confidence scores, and suggested tests
- **`creatives.json`** - Creative improvement recommendations with A/B test plans and priorities
- **`report.md`** - Executive summary for marketers with key findings and recommendations
- **`logs/<timestamp>/`** - Detailed execution traces including plan, data summaries, and evaluation results (JSON format)

### Example Output Structure:

**insights.json:**
```json
{
  "insights": [
    {
      "id": "insight_1",
      "hypothesis": "CTR in 'broad_interest' audience declined",
      "type": "creative",
      "supporting_metrics": [...],
      "suggested_test": "two-proportion z-test",
      "confidence": 0.6
    }
  ]
}
```

**creatives.json:**
```json
{
  "campaigns": [
    {
      "campaign_id": "broad_interest_q4_2025",
      "suggestions": [
        {
          "headline": "Save 20% Today",
          "transformation": "urgency + discount + social proof",
          "test_priority": "High"
        }
      ]
    }
  ]
}
```

## Architecture

### Agent System Design

The system implements a **Planner-Evaluator Loop** with 5 specialized agents:

1. **Planner Agent** - Decomposes user query into structured subtasks
2. **Data Agent** - Loads and summarizes dataset (aggregations, not full CSV)
3. **Insight Agent** - Generates hypotheses explaining performance patterns
4. **Evaluator Agent** - Validates hypotheses quantitatively (z-tests, chi-square)
5. **Creative Improvement Generator** - Produces new creative messages for low-CTR campaigns

### Data Flow Diagram

```mermaid
flowchart LR
    User["User Query"] --> Planner[Planner Agent]
    Planner --> Data[Data Agent]
    Data --> Insight[Insight Agent]
    Insight --> Evaluator[Evaluator Agent]
    Evaluator --> Decision{Confidence >= 0.6?}
    Decision -->|No| Planner
    Decision -->|Yes| Creative[Creative Agent]
    Creative --> Reports[Reports + Logs]
```

### Reflection & Retry Logic

- **Evaluator** returns confidence scores for each hypothesis
- If confidence < threshold (default 0.6), **Planner** adjusts strategy:
  - Expand date window (2x)
  - Change aggregation level (daily → weekly)
  - Merge low-volume segments
- Maximum 2 automatic retries before escalation

### Prompt Design Principles

All prompts follow structured reasoning format:
- **Format expectations**: JSON schema specifications
- **Reasoning structure**: Think → Analyze → Conclude pattern
- **Data summaries**: Use aggregated data, not raw CSV
- **Reflection logic**: Low-confidence triggers retry with modified approach

See `prompts/` directory for full prompt templates.

## Validation

### Statistical Tests Implemented

1. **Two-Proportion Z-Test**
   - Compares CTR/conversion rates between time periods or segments
   - Detects significant changes in click-through or conversion behavior

2. **Chi-Square Test**
   - Compares creative performance distributions
   - Identifies creative fatigue or audience saturation

### Confidence Scoring

Each insight includes:
- **Test results** - p-value, test statistic, degrees of freedom
- **Decision** - confirmed / rejected / inconclusive
- **Overall confidence** - 0.0 to 1.0 score based on:
  - Statistical significance (p < 0.05)
  - Sample size adequacy
  - Effect magnitude

## Development

### Running Tests

```bash
# Using pytest directly
python3 -m pytest tests/ -v

# Using Makefile
make test
```

### Code Quality

```bash
# Run all checks (black, flake8, mypy)
make lint

# Format code
make format
```

### Adding New Agents

1. Create agent class in `src/agents/`
2. Implement `__init__(config)` and core methods
3. Add corresponding prompt in `prompts/`
4. Update `src/run.py` orchestration
5. Document in `agent_graph.md`
6. Add tests in `tests/`

## Observability

### Logging Strategy

The system produces structured JSON logs for full traceability:

- **`logs/system.log`** - High-level execution flow
- **`logs/plan.json`** - Planner output with subtasks
- **`logs/data_summary.json`** - Data aggregations
- **`logs/insights_trace.json`** - Generated hypotheses
- **`logs/evaluations_trace.json`** - Test results and decisions
- **`logs/creatives_trace.json`** - Creative suggestions

All logs include timestamps, agent names, and input/output pairs.

### Langfuse Integration (Optional)

For production deployments, uncomment `langfuse` in `requirements.txt` and add API keys to config.

## Reproducibility

The system ensures reproducibility through:

1. **Random seed** - Set in `config.yaml` (default: 42)
2. **Pinned dependencies** - All versions specified in `requirements.txt`
3. **Configuration as code** - All thresholds in `config.yaml`
4. **Deterministic agents** - Rule-based logic for consistency
5. **Sample data included** - Small dataset for testing

## Troubleshooting

**Error: "File not found"**
- Ensure CSV is at `data/raw/facebook_ads_synthetic.csv`
- Check `use_sample_data` flag in config

**Error: "Module not found"**
- Run `pip3 install -r requirements.txt`
- Verify Python >= 3.10

**Low confidence results**
- System auto-retries up to 2 times
- Check `logs/` for detailed traces
- Verify data quality (no missing values, adequate sample size)

**Test failures**
- Run `make test` to see detailed errors
- Ensure all dependencies installed
- Check Python version compatibility

## Example Workflow

1. **User** asks: `"Analyze ROAS drop"`
2. **Planner** creates structured plan (time series, audience segmentation, creative analysis)
3. **Data Agent** loads CSV and computes aggregations (daily/weekly metrics by campaign, creative, audience)
4. **Insight Agent** generates hypotheses (e.g., "broad_interest CTR declined 40% week-over-week")
5. **Evaluator** runs z-tests, returns confidence 0.72 (confirmed)
6. **Creative Agent** suggests 2 new creative variants for underperforming campaigns
7. **System** outputs `insights.json`, `creatives.json`, `report.md`, and trace logs

## Limitations

- Currently uses rule-based insight generation (can be extended with LLMs)
- Assumes single currency and timezone
- Requires minimum data volume for statistical significance (n ≥ 30)
- Retry loop limited to 2 automatic iterations

## Future Enhancements

- **LLM Integration** - Natural language insights via GPT-4/Claude
- **Real-time API** - Direct Facebook Ads API integration
- **Interactive Dashboard** - Streamlit/Gradio UI for marketers
- **Multi-variate Testing** - Advanced experiment design recommendations
- **Budget Optimization** - Spend allocation across campaigns
- **Anomaly Detection** - Automated monitoring and alerts
- **Short-term Memory** - Cross-run insight tracking for iterative learning

## License

MIT License - See LICENSE file for details

## Contributing

Pull requests welcome! Please ensure:
- All tests pass (`make test`)
- Code is formatted (`make format`)
- New features include tests
- Documentation updated

## Contact

For questions or issues, please open a GitHub issue or contact the maintainer.

---

**Generated with ❤️ for Kasparro Applied AI Engineer Assignment**
# Kasparro-Agentic-Facebook-Performance-Analyst-Muhammed-Shaheem
