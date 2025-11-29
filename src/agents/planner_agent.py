
""" 
Planner Agent: converts user query into a plan of subtasks (JSON).
Provides retry logic suggestions when confidence is low.
"""
import datetime
from typing import Dict, Any, List
import logging

class PlannerAgent:
    def __init__(self, config: Dict[str, Any] = None):
        self.retry_count = 0
        self.config = config or {}

    def plan(self, query: str) -> Dict[str, Any]:
        today = datetime.date.today()
        query_lower = query.lower()

        # Parse query to determine focus areas
        focus_metrics = []
        focus_dimensions = []
        time_window = 90  # default

        # Detect metrics of interest
        if "roas" in query_lower or "return" in query_lower:
            focus_metrics.extend(["roas", "revenue", "spend"])
        if "ctr" in query_lower or "click" in query_lower:
            focus_metrics.extend(["ctr", "clicks", "impressions"])
        if "conversion" in query_lower or "purchase" in query_lower:
            focus_metrics.extend(["purchases", "revenue", "ctr"])
        if "spend" in query_lower or "cost" in query_lower or "budget" in query_lower:
            focus_metrics.extend(["spend", "roas", "ctr"])

        # Default metrics if none detected
        if not focus_metrics:
            focus_metrics = ["roas", "ctr", "impressions", "spend", "purchases"]

        # Detect dimensions of interest
        if "creative" in query_lower or "ad" in query_lower or "message" in query_lower:
            focus_dimensions.append("creative")
        if "audience" in query_lower or "targeting" in query_lower:
            focus_dimensions.append("audience")
        if "campaign" in query_lower:
            focus_dimensions.append("campaign")
        if "platform" in query_lower:
            focus_dimensions.append("platform")

        # Default dimensions if none detected
        if not focus_dimensions:
            focus_dimensions = ["creative", "audience", "campaign"]

        # Detect time period
        if "last 7 days" in query_lower or "week" in query_lower:
            time_window = 7
        elif "last 14 days" in query_lower or "two weeks" in query_lower:
            time_window = 14
        elif "last 30 days" in query_lower or "month" in query_lower:
            time_window = 30
        elif "last 60 days" in query_lower:
            time_window = 60

        # Detect analysis type
        analysis_type = "diagnostic"  # default
        if "why" in query_lower or "reason" in query_lower or "cause" in query_lower:
            analysis_type = "causal"
        elif "compare" in query_lower or "difference" in query_lower:
            analysis_type = "comparison"
        elif "improve" in query_lower or "optimize" in query_lower:
            analysis_type = "optimization"
        elif "identify" in query_lower or "find" in query_lower or "detect" in query_lower:
            analysis_type = "detection"

        # Build query-specific plan
        plan = {
            "query_summary": query,
            "query_type": analysis_type,
            "focus_metrics": list(set(focus_metrics)),
            "focus_dimensions": focus_dimensions,
            "time_window_days": time_window,
            "assumptions": [
                "Dataset contains 'date','campaign_name','adset_name','spend','impressions','clicks','ctr','purchases','revenue','roas','creative_type','creative_message','audience_type','platform','country'.",
                "Time-zone normalized; no multiple currencies"
            ],
            "plan": []
        }

        # Task 1: Time series analysis for primary metrics
        task1_desc = f"Analyze {', '.join(focus_metrics[:3])} trends over time"
        plan["plan"].append({
            "id": "p1",
            "description": task1_desc,
            "data_slice": {
                "start_date": (today - datetime.timedelta(days=time_window)).isoformat(),
                "end_date": today.isoformat(),
                "filters": {}
            },
            "aggregation": "daily" if time_window <= 30 else "weekly",
            "metrics": focus_metrics,
            "rationale": f"Track {analysis_type} patterns in key metrics"
        })

        # Task 2: Dimensional breakdown based on query focus
        if "creative" in focus_dimensions:
            task2_desc = f"Breakdown by creative type and message to identify performance drivers"
            dimension = "creative"
        elif "audience" in focus_dimensions:
            task2_desc = f"Breakdown by audience segments to find targeting issues"
            dimension = "audience"
        elif "campaign" in focus_dimensions:
            task2_desc = f"Breakdown by campaign to compare performance"
            dimension = "campaign"
        else:
            task2_desc = f"Breakdown by creative and audience to identify underperformers"
            dimension = "creative_audience"

        plan["plan"].append({
            "id": "p2",
            "description": task2_desc,
            "data_slice": {
                "start_date": (today - datetime.timedelta(days=time_window)).isoformat(),
                "end_date": today.isoformat(),
                "filters": {}
            },
            "aggregation": "weekly" if time_window > 30 else "daily",
            "metrics": focus_metrics,
            "dimension": dimension,
            "rationale": f"Identify {dimension}-level issues for {analysis_type} analysis"
        })

        # Task 3: Add comparative analysis for "why" questions
        if analysis_type == "causal" or "drop" in query_lower or "declin" in query_lower:
            plan["plan"].append({
                "id": "p3",
                "description": "Compare recent vs historical performance to identify changes",
                "data_slice": {
                    "recent_start": (today - datetime.timedelta(days=time_window//3)).isoformat(),
                    "recent_end": today.isoformat(),
                    "baseline_start": (today - datetime.timedelta(days=time_window)).isoformat(),
                    "baseline_end": (today - datetime.timedelta(days=time_window//3)).isoformat(),
                    "filters": {}
                },
                "aggregation": "period_comparison",
                "metrics": focus_metrics,
                "rationale": "Identify what changed between periods"
            })

        plan["required_outputs"] = {
            "aggregations": ["timeseries_by_campaign", "by_adset", "by_creative", "audience_cohort_metrics"],
            "tables": ["top_creatives_sample", "campaign_summary"],
            "plots": [f"{m}_trend" for m in focus_metrics[:2]]
        }

        logging.info("Planner produced query-specific plan with %d subtasks for: %s", len(plan["plan"]), query)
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
        """Generate a query-specific human-readable report"""

        # Extract query context
        query_context = insights.get("query_context", {})
        original_query = query_context.get("original_query", "Analysis")
        analysis_type = query_context.get("analysis_type", "diagnostic")
        focus_areas = query_context.get("focus_areas", [])

        lines = []

        # Query-specific title
        title_map = {
            "causal": "Root Cause Analysis Report",
            "diagnostic": "Performance Diagnostic Report",
            "comparison": "Comparative Analysis Report",
            "optimization": "Optimization Recommendations Report",
            "detection": "Issue Detection Report"
        }
        title = title_map.get(analysis_type, "Analysis Report")

        lines.append(f"# {title}\n")
        lines.append(f"**Query:** {original_query}\n")
        lines.append(f"**Analysis Type:** {analysis_type.title()}\n")
        if focus_areas:
            lines.append(f"**Focus Areas:** {', '.join(focus_areas).title()}\n")
        lines.append(f"**Date:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        lines.append("\n---\n")
        lines.append("\n## Executive Summary\n")
        lines.append(insights.get("summary_conclusion", "No summary available.") + "\n")

        # Add insight details with actual hypotheses
        lines.append("\n## Key Findings\n")
        insight_list = insights.get("insights", [])
        if insight_list:
            for idx, insight in enumerate(insight_list, 1):
                hypothesis = insight.get("hypothesis", "N/A")
                insight_type = insight.get("type", "unknown")
                confidence = insight.get("confidence", 0)

                lines.append(f"\n### Finding {idx}: {insight_type.title()} Issue\n")
                lines.append(f"**Hypothesis:** {hypothesis}\n\n")
                lines.append(f"**Confidence:** {confidence:.0%}\n\n")

                # Add supporting metrics
                metrics = insight.get("supporting_metrics", [])
                if metrics:
                    lines.append("**Supporting Data:**\n")
                    for metric in metrics[:3]:  # Limit to top 3
                        metric_name = metric.get("metric", "")
                        metric_value = metric.get("value", "")
                        metric_slice = metric.get("slice", "")
                        if metric_name and metric_value is not None:
                            lines.append(f"- {metric_name}: {metric_value} ({metric_slice})\n")
        else:
            lines.append("No significant findings detected.\n")

        lines.append("\n## Statistical Validation\n")
        eval_list = evaluations.get("evaluations", [])
        if eval_list:
            for e in eval_list:
                hypothesis_id = e.get('hypothesis_id', 'N/A')
                decision = e.get('decision', 'N/A')
                conf = e.get('overall_confidence', 0)

                status_icon = "✓" if decision == "confirmed" else "✗" if decision == "rejected" else "?"
                lines.append(f"- {status_icon} **{hypothesis_id}**: {decision.title()} (confidence: {conf:.0%})\n")
        else:
            lines.append("No statistical tests performed.\n")

        lines.append("\n## Creative Recommendations\n")
        campaign_list = creatives.get("campaigns", [])
        if campaign_list:
            for c in campaign_list:
                campaign_id = c.get('campaign_id', 'N/A')
                flag_reason = c.get('flag_reason', 'N/A')
                suggestions = c.get('suggestions', [])

                lines.append(f"\n### Campaign: {campaign_id}\n")
                lines.append(f"**Issue:** {flag_reason}\n")
                lines.append(f"**New Variants Suggested:** {len(suggestions)}\n\n")

                # Show top 2 suggestions
                for idx, sug in enumerate(suggestions[:2], 1):
                    headline = sug.get('headline', 'N/A')
                    priority = sug.get('test_priority', 'N/A')
                    lines.append(f"{idx}. **{headline}** (Priority: {priority})\n")
        else:
            lines.append("No creative recommendations generated.\n")

        # Next steps
        next_steps = insights.get("next_steps", [])
        if next_steps:
            lines.append("\n## Recommended Next Steps\n")
            for idx, step in enumerate(next_steps, 1):
                lines.append(f"{idx}. {step}\n")

        lines.append("\n---\n")
        lines.append(f"\n*Report generated by Kasparro Agentic FB Analyst*\n")

        return "\n".join(lines)
