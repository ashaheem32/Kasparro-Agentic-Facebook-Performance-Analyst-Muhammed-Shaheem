"""
Test suite for Evaluator Agent
Tests statistical validation functions and hypothesis evaluation logic
"""

import pytest
import numpy as np
from src.agents.evaluator_agent import EvaluatorAgent
from src.utils.stats_utils import two_proportion_z_test, chi2_test_creatives


class TestStatisticalFunctions:
    """Test core statistical test functions"""

    def test_two_proportion_z_test_significant_difference(self):
        """Test z-test detects significant difference"""
        # Group A: 100 successes out of 1000 (10%)
        # Group B: 150 successes out of 1000 (15%)
        result = two_proportion_z_test(
            clicks_a=100, imps_a=1000,
            clicks_b=150, imps_b=1000,
            alpha=0.05
        )

        assert result["p_value"] < 0.05, "Should detect significant difference"
        assert result["reject_null"] is True
        assert result["z_stat"] != 0

    def test_two_proportion_z_test_no_difference(self):
        """Test z-test with no difference"""
        # Same proportions: 10% vs 10%
        result = two_proportion_z_test(
            clicks_a=100, imps_a=1000,
            clicks_b=100, imps_b=1000,
            alpha=0.05
        )

        assert result["p_value"] > 0.05, "Should not detect difference"
        assert result["reject_null"] is False

    def test_two_proportion_z_test_edge_case_zero_impressions(self):
        """Test z-test handles zero impressions"""
        result = two_proportion_z_test(
            clicks_a=0, imps_a=0,
            clicks_b=50, imps_b=100,
            alpha=0.05
        )

        # Should handle gracefully (return inconclusive or special value)
        assert "p_value" in result
        assert "z_stat" in result

    def test_chi2_test_creatives(self):
        """Test chi-square test for creative performance"""
        # Creative A: 100 clicks, 900 non-clicks
        # Creative B: 150 clicks, 850 non-clicks
        result = chi2_test_creatives(
            clicks_a=100, non_clicks_a=900,
            clicks_b=150, non_clicks_b=850,
            alpha=0.05
        )

        assert "chi2_stat" in result
        assert "p_value" in result
        assert "reject_null" in result


class TestEvaluatorAgent:
    """Test Evaluator Agent functionality"""

    @pytest.fixture
    def config(self):
        """Test configuration"""
        return {
            "thresholds": {
                "confidence_min": 0.6,
                "alpha": 0.05
            }
        }

    @pytest.fixture
    def evaluator(self, config):
        """Create evaluator instance"""
        return EvaluatorAgent(config)

    @pytest.fixture
    def sample_insights(self):
        """Sample insights for testing"""
        return {
            "insights": [
                {
                    "id": "insight_1",
                    "hypothesis": "CTR declined in campaign A",
                    "type": "creative",
                    "suggested_test": "two-proportion z-test",
                    "supporting_metrics": [
                        {"metric": "ctr", "value": 0.05}
                    ]
                },
                {
                    "id": "insight_2",
                    "hypothesis": "Creative fatigue detected",
                    "type": "audience",
                    "suggested_test": "chi-square",
                    "supporting_metrics": []
                }
            ]
        }

    @pytest.fixture
    def sample_data_out(self):
        """Sample data output for testing"""
        return {
            "aggregations": {
                "audience_cohort_metrics": {
                    "rows": [
                        {
                            "audience_type": "broad_interest",
                            "ctr": 0.008,
                            "impressions": 50000,
                            "clicks": 400
                        }
                    ]
                },
                "by_creative": {
                    "top_n_by_impressions": [
                        {
                            "creative_message": "Test creative",
                            "impressions": 10000,
                            "clicks": 100
                        }
                    ]
                }
            }
        }

    def test_evaluator_initialization(self, evaluator, config):
        """Test evaluator initializes correctly"""
        assert evaluator.config == config
        assert evaluator.config["thresholds"]["confidence_min"] == 0.6

    def test_evaluator_processes_insights(self, evaluator, sample_insights, sample_data_out):
        """Test evaluator processes insights and returns evaluations"""
        result = evaluator.evaluate(sample_insights, sample_data_out)

        assert "evaluations" in result
        assert isinstance(result["evaluations"], list)
        assert len(result["evaluations"]) > 0

        # Check evaluation structure
        for evaluation in result["evaluations"]:
            assert "hypothesis_id" in evaluation
            assert "decision" in evaluation
            assert "overall_confidence" in evaluation
            assert evaluation["decision"] in ["confirmed", "rejected", "inconclusive"]

    def test_evaluator_confidence_scoring(self, evaluator, sample_insights, sample_data_out):
        """Test that confidence scores are within valid range"""
        result = evaluator.evaluate(sample_insights, sample_data_out)

        for evaluation in result["evaluations"]:
            confidence = evaluation["overall_confidence"]
            assert 0 <= confidence <= 1, f"Confidence {confidence} outside valid range [0, 1]"

    def test_evaluator_handles_empty_insights(self, evaluator):
        """Test evaluator handles empty insights gracefully"""
        empty_insights = {"insights": []}
        data_out = {"aggregations": {}}

        result = evaluator.evaluate(empty_insights, data_out)

        assert "evaluations" in result
        assert len(result["evaluations"]) == 0


class TestIntegration:
    """Integration tests for evaluator with realistic scenarios"""

    def test_full_evaluation_pipeline(self):
        """Test complete evaluation pipeline"""
        config = {
            "thresholds": {
                "confidence_min": 0.6,
                "alpha": 0.05
            }
        }

        evaluator = EvaluatorAgent(config)

        insights = {
            "insights": [
                {
                    "id": "test_insight",
                    "hypothesis": "ROAS decreased due to audience fatigue",
                    "type": "creative",
                    "suggested_test": "two-proportion z-test",
                    "supporting_metrics": [
                        {"metric": "roas", "value": 4.5}
                    ]
                }
            ]
        }

        data_out = {
            "aggregations": {
                "audience_cohort_metrics": {
                    "rows": [
                        {
                            "audience_type": "broad_interest",
                            "ctr": 0.009,
                            "impressions": 100000,
                            "clicks": 900
                        }
                    ]
                },
                "by_creative": {
                    "top_n_by_impressions": []
                }
            }
        }

        result = evaluator.evaluate(insights, data_out)

        # Verify result structure
        assert "evaluations" in result
        assert len(result["evaluations"]) == 1

        evaluation = result["evaluations"][0]
        assert evaluation["hypothesis_id"] == "test_insight"
        assert "decision" in evaluation
        assert "overall_confidence" in evaluation
        assert "test_results" in evaluation


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
