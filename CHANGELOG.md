# Changelog

All notable changes to the Kasparro Agentic FB Analyst project.

## [Unreleased]

### Added - Timestamped Report System (2025-11-29)

#### Features
- **Timestamped Report Storage**: Each analysis run is now saved in a timestamped subdirectory (format: `YYYYMMDD_HHMMSS`)
- **Historical Tracking**: Keep all past analysis runs organized in `reports/` and `logs/` directories
- **Latest Symlink**: Automatically created symlink to most recent run at `reports/latest/` and `logs/latest/`
- **Run History Utility**: New `list_runs.py` script to view all past analyses with metadata
- **Configurable**: Toggle timestamped vs flat structure via `use_timestamps` in config.yaml

#### New Files
- `src/utils/list_runs.py` - Utility to list and view past analysis runs
- Updated `src/run.py` - Timestamped directory creation and symlink management
- Updated `config/config.yaml` - Added `use_timestamps` configuration option

#### New Commands
```bash
make list-runs              # List all past analysis runs
python3 src/utils/list_runs.py  # Direct script execution
```

#### Directory Structure
```
reports/
├── 20251129_191228/     # Run 1: "Analyze ROAS drop"
│   ├── insights.json
│   ├── creatives.json
│   └── report.md
├── 20251129_191244/     # Run 2: "Why is CTR declining?"
│   ├── insights.json
│   ├── creatives.json
│   └── report.md
└── latest -> 20251129_191244/  # Symlink to most recent

logs/
├── 20251129_191228/
│   ├── system.log
│   ├── plan.json
│   ├── data_summary.json
│   ├── insights_trace.json
│   ├── evaluations_trace.json
│   └── creatives_trace.json
├── 20251129_191244/
│   └── ...
└── latest -> 20251129_191244/
```

#### Benefits
1. **Historical Comparison**: Compare insights across different time periods
2. **Experiment Tracking**: Track how different queries produce different insights
3. **Audit Trail**: Complete history of all analyses for compliance/review
4. **Easy Access**: Latest results always available via `latest/` symlink
5. **No Overwrites**: Previous runs never lost or overwritten

#### Configuration Example
```yaml
# config/config.yaml
output:
  reports_dir: "reports"
  logs_dir: "logs"
  use_timestamps: true  # Enable timestamped subdirectories
```

Set `use_timestamps: false` to revert to original flat structure behavior.

---

## Initial Release (2025-11-29)

### Added
- Multi-agent system with 5 specialized agents (Planner, Data, Insight, Evaluator, Creative)
- Planner-Evaluator reflection loop with automatic retry logic
- Statistical validation (two-proportion z-test, chi-square)
- Creative improvement generator with A/B test recommendations
- Comprehensive configuration system (config.yaml)
- Test suite with pytest
- Build automation with Makefile
- Structured JSON logging and traceability
- Documentation (README.md, data/README.md, agent_graph.md)
- Sample Facebook Ads dataset
