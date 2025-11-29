import os
from agents.planner_agent import PlannerAgent
from agents.data_agent import DataAgent
from agents.insight_agent import InsightAgent
from agents.evaluator_agent import EvaluatorAgent
from agents.creative_agent import CreativeAgent

def test_planner():
    p = PlannerAgent()
    plan = p.plan("Analyze ROAS drop")
    assert "plan" in plan

def test_data_loads():
    d = DataAgent()
    # Use provided sample CSV path; tests should be run in repo root
    path = "data/raw/facebook_ads_synthetic.csv"
    assert os.path.exists(path), "Place sample CSV at data/raw/facebook_ads_synthetic.csv"
    out = d.load_and_aggregate(path, {})
    assert "data_summary" in out

def test_flow_smoke():
    p = PlannerAgent().plan("Analyze ROAS drop")
    d = DataAgent().load_and_aggregate("data/raw/facebook_ads_synthetic.csv", p)
    i = InsightAgent().generate(d, p)
    e = EvaluatorAgent().evaluate(i, d)
    c = CreativeAgent().generate(d, e)
    assert isinstance(c, dict)
