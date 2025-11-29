#!/usr/bin/env python3
"""
Kasparro Agentic FB Analyst - Main Orchestration Script

Usage:
    python src/run.py "Analyze ROAS drop"
"""

import sys
import json
import yaml
from pathlib import Path
import logging
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.planner_agent import PlannerAgent
from src.agents.data_agent import DataAgent
from src.agents.insight_agent import InsightAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.agents.creative_agent import CreativeAgent
from src.utils.logger import setup_logging

ROOT = Path(__file__).parent.parent
CONFIG_PATH = ROOT / "config" / "config.yaml"

def load_config():
    """Load configuration from config.yaml"""
    with open(CONFIG_PATH, 'r') as f:
        return yaml.safe_load(f)

def main(query: str):
    # Load configuration
    config = load_config()

    # Create timestamp for this run
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Setup paths
    if config['data']['use_sample_data']:
        data_path = ROOT / config['data']['sample_csv_path']
    else:
        data_path = ROOT / config['data']['full_csv_path']

    # Create timestamped directories
    use_timestamps = config['output'].get('use_timestamps', True)

    if use_timestamps:
        # Create run-specific subdirectories
        run_dir = ROOT / config['output']['reports_dir'] / timestamp
        run_dir.mkdir(parents=True, exist_ok=True)

        log_dir = ROOT / config['output']['logs_dir'] / timestamp
        log_dir.mkdir(parents=True, exist_ok=True)

        out_insights = run_dir / "insights.json"
        out_creatives = run_dir / "creatives.json"
        out_report = run_dir / "report.md"

        # Also create symlinks to latest
        latest_report_dir = ROOT / config['output']['reports_dir'] / "latest"
        latest_log_dir = ROOT / config['output']['logs_dir'] / "latest"

        # Remove old symlinks if they exist
        if latest_report_dir.exists() or latest_report_dir.is_symlink():
            latest_report_dir.unlink()
        if latest_log_dir.exists() or latest_log_dir.is_symlink():
            latest_log_dir.unlink()

        # Create new symlinks
        latest_report_dir.symlink_to(timestamp, target_is_directory=True)
        latest_log_dir.symlink_to(timestamp, target_is_directory=True)
    else:
        # Use flat structure (original behavior)
        reports_dir = ROOT / config['output']['reports_dir']
        reports_dir.mkdir(exist_ok=True)

        out_insights = ROOT / config['output']['insights_file']
        out_creatives = ROOT / config['output']['creatives_file']
        out_report = ROOT / config['output']['report_file']

        log_dir = ROOT / config['output']['logs_dir']
        log_dir.mkdir(exist_ok=True)

    # Setup logging
    setup_logging(log_dir / "system.log")
    logging.info("Starting orchestration for query: %s", query)
    logging.info("Configuration loaded: confidence_min=%s, retry_max=%s",
                 config['thresholds']['confidence_min'],
                 config['thresholds']['retry_max'])

    # Initialize agents
    planner = PlannerAgent(config)
    plan = planner.plan(query)

    # Log plan
    with (log_dir / "plan.json").open("w") as f:
        json.dump(plan, f, indent=2)

    data_agent = DataAgent(config)
    data_out = data_agent.load_and_aggregate(data_path, plan)

    # Log data summary
    with (log_dir / "data_summary.json").open("w") as f:
        json.dump(data_out, f, indent=2, default=str)

    insight_agent = InsightAgent(config)
    insights = insight_agent.generate(data_out, plan)

    # Log insights
    with (log_dir / "insights_trace.json").open("w") as f:
        json.dump(insights, f, indent=2)

    evaluator = EvaluatorAgent(config)
    evaluations = evaluator.evaluate(insights, data_out)

    # Log evaluations
    with (log_dir / "evaluations_trace.json").open("w") as f:
        json.dump(evaluations, f, indent=2)

    # Reflection: if any evaluation low confidence, trigger planner retry
    confidence_min = config['thresholds']['confidence_min']
    retry_max = config['thresholds']['retry_max']

    low_conf = [e for e in evaluations["evaluations"] if e["overall_confidence"] < confidence_min]
    if low_conf and planner.retry_count < retry_max:
        logging.info("Low confidence detected; planner will request retry action")
        retry_plan = planner.request_retry(plan, reason="low_confidence", evaluations=evaluations)

        # Log retry plan
        with (log_dir / "retry_plan.json").open("w") as f:
            json.dump(retry_plan, f, indent=2)

        data_out = data_agent.load_and_aggregate(data_path, retry_plan)
        insights = insight_agent.generate(data_out, retry_plan)
        evaluations = evaluator.evaluate(insights, data_out)

        # Log retry results
        with (log_dir / "retry_evaluations.json").open("w") as f:
            json.dump(evaluations, f, indent=2)

    # Select campaigns/adsets for creative suggestions
    creative_agent = CreativeAgent(config)
    creatives = creative_agent.generate(data_out, evaluations)

    # Log creative suggestions
    with (log_dir / "creatives_trace.json").open("w") as f:
        json.dump(creatives, f, indent=2)

    # Save outputs
    with out_insights.open("w") as f:
        json.dump(insights, f, indent=2)
    with out_creatives.open("w") as f:
        json.dump(creatives, f, indent=2)

    # Produce a human-readable report
    report = planner.summarize_report(insights, evaluations, creatives)
    with out_report.open("w") as f:
        f.write(report)

    logging.info("Run complete. Outputs written to %s, %s, %s", out_insights, out_creatives, out_report)
    print(f"\n✓ Analysis complete!")
    if use_timestamps:
        print(f"  - Run ID: {timestamp}")
        print(f"  - Reports: {run_dir}/")
        print(f"  - Logs: {log_dir}/")
        print(f"  - Latest (symlink): {ROOT / config['output']['reports_dir'] / 'latest'}/")
    else:
        print(f"  - Insights: {out_insights}")
        print(f"  - Creatives: {out_creatives}")
        print(f"  - Report: {out_report}")
        print(f"  - Logs: {log_dir}/")

    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python src/run.py \"Your analysis query\"")
        sys.exit(1)
    main(sys.argv[1])
