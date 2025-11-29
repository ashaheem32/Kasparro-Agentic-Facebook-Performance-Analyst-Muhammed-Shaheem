#!/usr/bin/env python3
"""
Main orchestration script.

Usage:
    python run.py "Analyze ROAS drop"
"""

import sys
import json
from pathlib import Path
import logging
from agents.planner_agent import PlannerAgent
from agents.data_agent import DataAgent
from agents.insight_agent import InsightAgent
from agents.evaluator_agent import EvaluatorAgent
from agents.creative_agent import CreativeAgent
from utils.logger import setup_logging

ROOT = Path(__file__).parent
DATA_PATH = ROOT / "data" / "raw" / "facebook_ads_synthetic.csv"
OUT_INSIGHTS = ROOT / "insights.json"
OUT_CREATIVES = ROOT / "creatives.json"
OUT_REPORT = ROOT / "report.md"
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

def main(query: str):
    setup_logging(LOG_DIR / "system.log")
    logging.info("Starting orchestration for query: %s", query)

    planner = PlannerAgent()
    plan = planner.plan(query)

    data_agent = DataAgent()
    data_out = data_agent.load_and_aggregate(DATA_PATH, plan)

    insight_agent = InsightAgent()
    insights = insight_agent.generate(data_out, plan)

    evaluator = EvaluatorAgent()
    evaluations = evaluator.evaluate(insights, data_out)

    # Reflection: if any evaluation low confidence, trigger planner retry
    low_conf = [e for e in evaluations["evaluations"] if e["overall_confidence"] < 0.6]
    if low_conf and planner.retry_count < 2:
        logging.info("Low confidence detected; planner will request retry action")
        retry_plan = planner.request_retry(plan, reason="low_confidence", evaluations=evaluations)
        data_out = data_agent.load_and_aggregate(DATA_PATH, retry_plan)
        insights = insight_agent.generate(data_out, retry_plan)
        evaluations = evaluator.evaluate(insights, data_out)

    # Select campaigns/adsets for creative suggestions
    creative_agent = CreativeAgent()
    creatives = creative_agent.generate(data_out, evaluations)

    # Save outputs
    with OUT_INSIGHTS.open("w") as f:
        json.dump(insights, f, indent=2)
    with OUT_CREATIVES.open("w") as f:
        json.dump(creatives, f, indent=2)

    # Produce a human-readable report
    report = planner.summarize_report(insights, evaluations, creatives)
    with OUT_REPORT.open("w") as f:
        f.write(report)

    logging.info("Run complete. Outputs written to %s, %s, %s", OUT_INSIGHTS, OUT_CREATIVES, OUT_REPORT)
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run.py \"Your analysis query\"")
        sys.exit(1)
    main(sys.argv[1])
