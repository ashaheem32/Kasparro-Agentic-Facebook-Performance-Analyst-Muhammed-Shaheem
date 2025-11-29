
"""
Creative Improvement Generator: propose creative alternatives grounded in dataset messaging.
Deterministic generator for testability; extend to use an LLM for creative variety/scaling.
"""
from typing import Dict, Any
import logging

class CreativeAgent:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    def generate(self, data_out: Dict[str, Any], evaluations: Dict[str, Any]) -> Dict[str, Any]:
        # Identify campaigns flagged in evaluations (simple heuristic)
        campaigns = []
        # If any evaluation has decision 'confirmed' and hypothesis_type 'creative' or 'audience', pick a campaign id placeholder
        flagged = any(e['decision'] == 'confirmed' for e in evaluations.get("evaluations", []))
        if flagged:
            # For demo create a single campaign output
            campaigns.append({
                "campaign_id": "broad_interest_q4_2025",
                "flag_reason": "low_ctr",
                "existing_examples": [r["creative_message"] for r in data_out["aggregations"]["by_creative"]["top_n_by_impressions"][:3] if "creative_message" in r],
                "suggestions": [
                    {
                        "id": "s1",
                        "headline": "Save 20% Today",
                        "primary_text": "Limited stock — grab our best-selling product with 20% off + free returns. Ends soon.",
                        "cta_suggestion": ["Shop now"],
                        "source_inspiration": ["Limited time — 20% off"],
                        "transformation": "urgency + discount + social proof",
                        "estimated_impact": {"ctr": "medium", "conversion": "medium", "confidence": 0.7},
                        "test_priority": "High",
                        "rationale": "Combines discount + social proof to increase click intent."
                    },
                    {
                        "id": "s2",
                        "headline": "Why shoppers love it",
                        "primary_text": "5-star reviews call this our comfiest product. Free shipping on orders over $30 — risk-free trial.",
                        "cta_suggestion": ["Learn more"],
                        "source_inspiration": ["Best seller: customer favorite", "Free shipping over $50"],
                        "transformation": "social proof + lower friction",
                        "estimated_impact": {"ctr": "large", "conversion": "small", "confidence": 0.6},
                        "test_priority": "High",
                        "rationale": "Social proof increases CTR for broad audiences."
                    }
                ],
                "creative_testing_plan": "1) Launch top 3 variants with 20% traffic each vs control 40%. 2) Run until each variant has 1000 clicks or 7 days. 3) Primary metric: CTR; secondary: conversion/ROAS."
            })
        logging.info("CreativeAgent generated %d campaign suggestions", len(campaigns))
        return {"campaigns": campaigns}
