
"""
Insight Agent: consumes DataAgent output and Planner plan to produce hypotheses.
This module is deterministic for reproducibility; replace or extend to call an LLM for richer natural-language insights.
"""
from typing import Dict, Any, List
import logging

class InsightAgent:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    def generate(self, data_out: Dict[str, Any], plan: Dict[str, Any]) -> Dict[str, Any]:
        insights = []
        query = plan.get("query_summary", "").lower()
        query_type = plan.get("query_type", "diagnostic")
        focus_metrics = plan.get("focus_metrics", ["roas", "ctr"])
        focus_dimensions = plan.get("focus_dimensions", ["creative", "audience"])

        # Generate query-specific insights based on focus areas
        insight_id = 1

        # ROAS-focused insights
        if "roas" in focus_metrics or "roas" in query:
            audience_rows = data_out["aggregations"]["audience_cohort_metrics"]["rows"]

            # Find worst performing audience
            if audience_rows:
                worst_audience = min(audience_rows, key=lambda x: x.get("roas", 0))
                best_audience = max(audience_rows, key=lambda x: x.get("roas", 0))

                roas_diff = best_audience.get("roas", 0) - worst_audience.get("roas", 0)

                insights.append({
                    "id": f"insight_{insight_id}",
                    "hypothesis": f"ROAS in '{worst_audience['audience_type']}' audience is {abs(roas_diff):.1f}x lower than '{best_audience['audience_type']}', indicating potential audience saturation or poor targeting.",
                    "type": "audience",
                    "direction": "decrease" if "drop" in query or "declin" in query else "variance",
                    "supporting_metrics": [
                        {"metric": "roas", "value": float(worst_audience.get("roas", 0)), "slice": f"{worst_audience['audience_type']}"},
                        {"metric": "roas", "value": float(best_audience.get("roas", 0)), "slice": f"{best_audience['audience_type']}"}
                    ],
                    "suggested_test": "two-proportion z-test",
                    "confidence": 0.65,
                    "notes": f"Query-specific insight for: {query_type} analysis"
                })
                insight_id += 1

        # CTR-focused insights
        if "ctr" in focus_metrics or "ctr" in query or "click" in query:
            by_creative = data_out["aggregations"]["by_creative"]["top_n_by_impressions"]

            if len(by_creative) >= 2:
                # Calculate average CTR
                avg_ctr = sum(r.get("ctr", 0) for r in by_creative) / len(by_creative)
                low_ctr_creatives = [r for r in by_creative if r.get("ctr", 0) < avg_ctr * 0.8]

                if low_ctr_creatives:
                    insights.append({
                        "id": f"insight_{insight_id}",
                        "hypothesis": f"{len(low_ctr_creatives)} creative(s) have CTR 20%+ below average ({avg_ctr:.4f}), suggesting creative fatigue or poor ad copy.",
                        "type": "creative",
                        "direction": "decrease",
                        "supporting_metrics": [
                            {"metric": "ctr", "value": float(r.get("ctr", 0)), "slice": r.get("creative_message", "Unknown")[:30]}
                            for r in low_ctr_creatives[:2]
                        ],
                        "suggested_test": "chi-square",
                        "confidence": 0.70,
                        "notes": "Creative performance analysis based on query focus"
                    })
                    insight_id += 1

        # Creative concentration insight (always relevant)
        if "creative" in focus_dimensions:
            by_creative = data_out["aggregations"]["by_creative"]["top_n_by_impressions"]
            if len(by_creative) >= 3:
                top_three = by_creative[:3]
                sum_imp = sum([r["impressions"] for r in top_three])
                total_imp = sum([r["impressions"] for r in by_creative])
                share = sum_imp / total_imp if total_imp else 0

                if share > 0.6:
                    insights.append({
                        "id": f"insight_{insight_id}",
                        "hypothesis": f"Top 3 creatives dominate {share*100:.1f}% of impressions, indicating over-concentration and potential audience fatigue.",
                        "type": "creative",
                        "direction": "concentration",
                        "supporting_metrics": [
                            {"metric": "impression_share", "value": round(share, 3), "slice": "top 3 creatives"},
                            {"metric": "avg_roas", "value": round(sum(r.get("roas", 0) for r in top_three) / 3, 2), "slice": "top 3"}
                        ],
                        "suggested_test": "chi-square",
                        "confidence": 0.60,
                        "notes": "Creative diversity analysis"
                    })
                    insight_id += 1

        # Spend efficiency insight
        if "spend" in focus_metrics or "cost" in query or "budget" in query:
            audience_rows = data_out["aggregations"]["audience_cohort_metrics"]["rows"]
            if audience_rows:
                # Find high spend, low ROAS audiences
                inefficient = [r for r in audience_rows if r.get("roas", 0) < 3.0]

                if inefficient:
                    total_waste = sum(r.get("spend", 0) for r in inefficient)
                    insights.append({
                        "id": f"insight_{insight_id}",
                        "hypothesis": f"{len(inefficient)} audience segment(s) with ROAS < 3.0 are consuming ${total_waste:.2f} in spend inefficiently.",
                        "type": "budget",
                        "direction": "inefficiency",
                        "supporting_metrics": [
                            {"metric": "spend", "value": float(r.get("spend", 0)), "slice": r.get("audience_type", "Unknown")}
                            for r in inefficient[:2]
                        ],
                        "suggested_test": "cost-benefit analysis",
                        "confidence": 0.75,
                        "notes": "Budget optimization opportunity"
                    })
                    insight_id += 1

        # Generate query-appropriate summary
        if not insights:
            summary = f"No significant issues detected for {query_type} analysis of {', '.join(focus_metrics[:2])}."
            next_steps = ["Expand analysis time window", "Check data quality"]
        else:
            primary_types = list(set(i["type"] for i in insights))
            summary = f"Analyzed {len(insights)} hypotheses for {query_type} analysis. Primary issues: {', '.join(primary_types)}."
            next_steps = [
                f"Validate {i['id']} using {i['suggested_test']}" for i in insights[:2]
            ]

        output = {
            "insights": insights,
            "summary_conclusion": summary,
            "next_steps": next_steps,
            "query_context": {
                "original_query": plan.get("query_summary"),
                "analysis_type": query_type,
                "focus_areas": focus_dimensions
            }
        }

        logging.info("InsightAgent generated %d query-specific insights for: %s", len(insights), query)
        return output
