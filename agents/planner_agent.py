
""" 
Planner Agent: converts user query into a plan of subtasks (JSON).
Provides retry logic suggestions when confidence is low.
"""
import datetime
from typing import Dict, Any, List
import logging

class PlannerAgent:
    def __init__(self):
        self.retry_count = 0

    def plan(self, query: str) -> Dict[str, Any]:
        today = datetime.date.today()
        plan = {
            "query_summary": query,
            "assumptions": [
                "Dataset contains 'date','campaign_name','adset_name','spend','impressions','clicks','ctr','purchases','revenue','roas','creative_type','creative_message','audience_type','platform','country'.",
                "Time-zone normalized; no multiple currencies"
            ],
            "plan": [
                {
                    "id": "p1",
                    "description": "Compute overall time-series metrics and detect ROAS/CTR change-points",
                    "data_slice": {"start_date": (today - datetime.timedelta(days=90)).isoformat(), "end_date": today.isoformat(), "filters": {}},
                    "aggregation": "daily",
                    "metrics": ["roas", "ctr", "impressions", "spend", "purchases"],
                    "rationale": "Baseline and recent trend detection"
                },
                {
                    "id": "p2",
                    "description": "Aggregate by audience_type and creative message to identify underperforming creatives",
                    "data_slice": {"start_date": (today - datetime.timedelta(days=90)).isoformat(), "end_date": today.isoformat(), "filters": {}},
                    "aggregation": "weekly",
                    "metrics": ["impressions", "ctr", "roas", "purchases"],
                    "rationale": "Find creative-led declines and audience differences"
                }
            ],
            "required_outputs": {
                "aggregations": ["timeseries_by_campaign", "by_adset", "by_creative", "audience_cohort_metrics"],
                "tables": ["top_creatives_sample", "campaign_summary"],
                "plots": ["roas_trend", "ctr_trend_by_campaign"]
            }
        }
        logging.info("Planner produced plan with %d subtasks", len(plan["plan"]))
        return plan

    def request_retry(self, previous_plan: Dict[str, Any], reason: str, evaluations: Dict[str, Any]) -> Dict[str, Any]:
        # Simple retry action: expand date window by 2x
        self.retry_count += 1
        start = previous_plan["plan"][0]["data_slice"]["start_date"]
        # expand earlier by doubling time window
        import datetime
        old_start = datetime.date.fromisoformat(start)
        span = datetime.date.today() - old_start
        new_start = (old_start - span).isoformat()
        new_plan = previous_plan.copy()
        for sub in new_plan["plan"]:
            sub["data_slice"]["start_date"] = new_start
            sub["aggregation"] = "weekly" if sub["aggregation"] == "daily" else sub["aggregation"]
        new_plan["retry_action"] = {"type": "expand_window", "new_start_date": new_start, "reason": reason}
        logging.info("Planner retry: expanded window to start=%s", new_start)
        return new_plan

    def summarize_report(self, insights: Dict[str, Any], evaluations: Dict[str, Any], creatives: Dict[str, Any]) -> str:
        # produce a short human report (basic)
        lines = []
        lines.append("# Automated ROAS Diagnostic Report\n")
        lines.append("## Summary\n")
        lines.append(insights.get("summary_conclusion", "No summary available.") + "\n")
        lines.append("## Validated Insights\n")
        for e in evaluations.get("evaluations", []):
            lines.append(f"- {e['hypothesis_id']}: decision={e['decision']}, confidence={e['overall_confidence']}\n")
        lines.append("\n## Creative Suggestions\n")
        for c in creatives.get("campaigns", []):
            lines.append(f"- {c['campaign_id']}: {c['flag_reason']}, suggestions={len(c['suggestions'])}\n")
        return "\n".join(lines)
