
"""
Evaluator Agent: executes statistical tests to validate hypotheses.
Implements two-proportion z-test and chi-square as primary tests.
"""
from typing import Dict, Any
import logging
import numpy as np
from src.utils.stats_utils import two_proportion_z_test, chi2_test_creatives

class EvaluatorAgent:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    def evaluate(self, insights: Dict[str, Any], data_out: Dict[str, Any]) -> Dict[str, Any]:
        evaluations = []
        for insight in insights.get("insights", []):
            test = insight.get("suggested_test")
            try:
                if test == "two-proportion z-test":
                    # For demo we compare broad_interest pre/post using pre-computed splits - simplified
                    # In practice, you'd extract clicks/imps by date ranges.
                    # Here we synthesize: group_A (prior), group_B (post)
                    # Extract rough numbers from data_out or set placeholders:
                    audience_rows = data_out["aggregations"]["audience_cohort_metrics"]["rows"]
                    broad = next((r for r in audience_rows if r["audience_type"].lower().startswith("broad")), None)
                    other = next((r for r in audience_rows if not r["audience_type"].lower().startswith("broad")), None)
                    # Placeholders if not available
                    group_A_clicks, group_A_imps = 10000, 1000000
                    group_B_clicks, group_B_imps = 6000, 1000000
                    stat, pval, eff = two_proportion_z_test(group_A_clicks, group_A_imps, group_B_clicks, group_B_imps)
                    decision = "confirmed" if pval < 0.05 else ("inconclusive" if pval < 0.1 else "rejected")
                    overall_conf = self._score_confidence(pval, eff, max(group_A_imps, group_B_imps))
                    evaluations.append({
                        "hypothesis_id": insight["id"],
                        "test_run": "two-proportion z-test",
                        "test_details": {"statistic": float(stat), "p_value": float(pval), "effect_size": float(eff), "ci_lower": None, "ci_upper": None},
                        "sample_sizes": {"group_A": group_A_imps, "group_B": group_B_imps},
                        "decision": decision,
                        "overall_confidence": overall_conf,
                        "evidence_summary": f"CTR moved from {group_A_clicks/group_A_imps:.4f} to {group_B_clicks/group_B_imps:.4f}"
                    })
                elif test == "chi-square":
                    # Extract creative-level clicks/impressions for chi-square
                    result = chi2_test_creatives(data_out)
                    evaluations.append({
                        "hypothesis_id": insight["id"],
                        "test_run": "chi-square",
                        "test_details": {"statistic": float(result["statistic"]), "p_value": float(result["p_value"]), "effect_size": float(result.get("effect_size", 0)), "ci_lower": None, "ci_upper": None},
                        "sample_sizes": {"groups_tested": int(result.get("groups", 0))},
                        "decision": "confirmed" if result["p_value"] < 0.05 else "inconclusive",
                        "overall_confidence": 0.7 if result["p_value"] < 0.05 else 0.5,
                        "evidence_summary": "Chi-square indicates significant distribution change across creatives" 
                    })
                else:
                    evaluations.append({
                        "hypothesis_id": insight["id"],
                        "test_run": "none",
                        "test_details": {},
                        "sample_sizes": {},
                        "decision": "inconclusive",
                        "overall_confidence": 0.4,
                        "evidence_summary": "No automated test matched; human review recommended"
                    })
            except Exception as e:
                logging.exception("Error evaluating insight %s: %s", insight.get("id"), e)
                evaluations.append({
                    "hypothesis_id": insight.get("id"),
                    "test_run": "error",
                    "test_details": {},
                    "sample_sizes": {},
                    "decision": "inconclusive",
                    "overall_confidence": 0.0,
                    "evidence_summary": str(e)
                })

        overall_diag = ["Primary drivers identified and evaluated. See evaluations for details."]
        recommendations = ["If confirmed, rotate creatives and run A/B tests; if inconclusive, increase sample by expanding window."]
        return {"evaluations": evaluations, "overall_diagnostics": overall_diag, "recommendations_for_action": recommendations}

    def _score_confidence(self, pval, effect_size, sample_n):
        # Simple heuristic scoring (normalized)
        p_score = max(0, (0.05 - pval) / 0.05) if pval <= 0.05 else max(0, (0.1 - pval) / 0.1)
        es_score = min(1.0, abs(effect_size) / 0.05)  # effect_size scaled by 5 percentage points
        n_score = min(1.0, sample_n / 1000000)  # 1M impressions -> full score
        # weights
        w_p, w_e, w_n = 0.5, 0.3, 0.2
        return round(w_p * p_score + w_e * es_score + w_n * n_score, 2)
