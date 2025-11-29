
"""
Retry logic helpers for planner to decide how to alter plan on low-confidence.
"""
def expand_window(plan, factor=2):
    # Expand the first plan subtask start_date earlier by factor of original span
    import datetime
    old_start = datetime.date.fromisoformat(plan["plan"][0]["data_slice"]["start_date"])
    end = datetime.date.fromisoformat(plan["plan"][0]["data_slice"]["end_date"])
    span = end - old_start
    new_start = (old_start - span * (factor - 1)).isoformat()
    for s in plan["plan"]:
        s["data_slice"]["start_date"] = new_start
        if s["aggregation"] == "daily":
            s["aggregation"] = "weekly"
    plan["retry_action"] = {"type": "expand_window", "new_start_date": new_start}
    return plan
