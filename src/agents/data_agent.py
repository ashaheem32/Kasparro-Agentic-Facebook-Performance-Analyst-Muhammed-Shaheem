
"""
Data Agent: loads CSV and computes required aggregations and summaries.
"""
import pandas as pd
import numpy as np
import logging
from typing import Dict, Any

class DataAgent:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}

    def _load_csv(self, path):
        logging.info("Loading CSV from %s", path)
        df = pd.read_csv(path, parse_dates=["date"])
        return df

    def load_and_aggregate(self, csv_path, plan) -> Dict[str, Any]:
        # Load
        df = self._load_csv(csv_path)
        # Basic summary
        data_summary = {
            "date_range": {"min_date": str(df["date"].min().date()), "max_date": str(df["date"].max().date()), "days": (df["date"].max() - df["date"].min()).days + 1},
            "total_spend": float(df["spend"].sum()),
            "total_impressions": int(df["impressions"].sum()),
            "total_clicks": int(df["clicks"].sum()),
            "total_purchases": int(df["purchases"].sum()),
            "overall_roas": float((df["revenue"].sum() / df["spend"].sum()) if df["spend"].sum() > 0 else np.nan)
        }

        # timeseries_by_campaign (sample top N)
        ts = df.groupby(["date", "campaign_name"], as_index=False).agg({"spend":"sum", "impressions":"sum", "clicks":"sum", "purchases":"sum", "revenue":"sum"})
        ts["ctr"] = ts["clicks"] / ts["impressions"].replace(0, pd.NA)
        ts["roas"] = ts["revenue"] / ts["spend"].replace(0, pd.NA)
        sample_rows = ts.sort_values("impressions", ascending=False).head(10).to_dict(orient="records")
        summary_stats = {"ctr_mean": float(ts["ctr"].mean(skipna=True)), "ctr_median": float(ts["ctr"].median(skipna=True)), "roas_mean": float(ts["roas"].mean(skipna=True)), "roas_median": float(ts["roas"].median(skipna=True))}

        # by_creative
        by_creative = df.groupby(["creative_message", "creative_type"], as_index=False).agg({"impressions":"sum", "clicks":"sum", "purchases":"sum", "revenue":"sum", "spend":"sum"})
        by_creative["ctr"] = by_creative["clicks"] / by_creative["impressions"].replace(0, pd.NA)
        by_creative["roas"] = by_creative["revenue"] / by_creative["spend"].replace(0, pd.NA)
        top_n = by_creative.sort_values("impressions", ascending=False).head(10).to_dict(orient="records")
        sparse_flags = []
        for _, r in by_creative.iterrows():
            sparse_flags.append({"creative_message": r["creative_message"], "sparse": bool(r["impressions"] < 1000)})

        # audience cohorts
        audience = df.groupby("audience_type", as_index=False).agg({"impressions":"sum", "clicks":"sum", "purchases":"sum", "revenue":"sum"})
        audience["ctr"] = audience["clicks"] / audience["impressions"].replace(0, pd.NA)
        audience["roas"] = audience["revenue"] / (df.groupby("audience_type")["spend"].sum().replace(0, pd.NA))
        audience_rows = audience.to_dict(orient="records")

        aggregations = {
            "timeseries_by_campaign": {
                "columns": ["date","campaign_name","spend","impressions","clicks","ctr","purchases","revenue","roas"],
                "sample_rows": sample_rows,
                "summary_stats": summary_stats
            },
            "by_creative": {
                "columns": ["creative_message","creative_type","impressions","clicks","ctr","purchases","revenue","roas"],
                "top_n_by_impressions": top_n,
                "sparse_flags": sparse_flags
            },
            "audience_cohort_metrics": {
                "columns": ["audience_type","impressions","ctr","roas","purchases"],
                "rows": audience_rows
            }
        }

        warnings = []
        if data_summary["total_impressions"] == 0:
            warnings.append("No impressions in dataset")
        # Quick seasonality check (spike detection)
        daily = df.groupby("date", as_index=False).agg({"impressions":"sum"})
        if daily["impressions"].max() > 3 * daily["impressions"].median():
            warnings.append("Detected spikes in impressions; inspect campaign-level changes")

        metadata = {"rows_loaded": len(df), "columns_loaded": len(df.columns)}

        output = {"data_summary": data_summary, "aggregations": aggregations, "warnings": warnings, "metadata": metadata}
        logging.info("DataAgent produced aggregations and summary")
        return output
