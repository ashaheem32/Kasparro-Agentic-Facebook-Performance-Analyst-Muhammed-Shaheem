
"""
Insight Agent: consumes DataAgent output and Planner plan to produce hypotheses.
This module is deterministic for reproducibility; replace or extend to call an LLM for richer natural-language insights.
"""
from typing import Dict, Any, List
import logging

class InsightAgent:
    def generate(self, data_out: Dict[str, Any], plan: Dict[str, Any]) -> Dict[str, Any]:
        insights = []
        # Simple rule-based hypotheses for demo
        audience_rows = data_out["aggregations"]["audience_cohort_metrics"]["rows"]
        # Find broad_interest row
        broad = next((r for r in audience_rows if r["audience_type"].lower().startswith("broad")), None)
        if broad:
            # Compare weekly medians using available summary
            prior_ctr = broad.get("ctr", None)
            # We'll craft supporting metrics from summary sample or placeholder
            insights.append({
                "id": "insight_1",
                "hypothesis": f"CTR in '{broad['audience_type']}' audience appears low relative to other cohorts, potentially causing ROAS decline.",
                "type": "creative",
                "direction": "decrease",
                "supporting_metrics": [
                    {"metric": "ctr", "value": float(broad.get("ctr", 0)), "slice": f"{broad['audience_type']} (recent)"},
                ],
                "suggested_test": "two-proportion z-test",
                "confidence": 0.6,
                "notes": "Rule-based initial hypothesis; evaluate with statistical test."
            })
        # Check creative concentration
        by_creative = data_out["aggregations"]["by_creative"]["top_n_by_impressions"]
        if len(by_creative) >= 3:
            top_three = by_creative[:3]
            sum_imp = sum([r["impressions"] for r in top_three])
            total_imp = sum([r["impressions"] for r in data_out["aggregations"]["by_creative"]["top_n_by_impressions"]])
            share = sum_imp / total_imp if total_imp else 0
            insights.append({
                "id": "insight_2",
                "hypothesis": "Top creatives concentrate impressions and may be underperforming relative to average ROAS.",
                "type": "audience",
                "direction": "decrease",
                "supporting_metrics": [
                    {"metric": "top3_impression_share", "value": round(share, 3), "slice": "top 3 creatives"}
                ],
                "suggested_test": "chi-square",
                "confidence": 0.55,
                "notes": "If share > 0.5 and these creatives have lower ROAS, audience fatigue may occur."
            })
        summary = "Preliminary insights identify creative-driven CTR issues in broad audiences. Run quantitative tests."
        next_steps = ["Run z-test for CTR pre/post change date", "Run chi-square across creatives by time segment"]
        output = {"insights": insights, "summary_conclusion": summary, "next_steps": next_steps}
        logging.info("InsightAgent generated %d insights", len(insights))
        return output
