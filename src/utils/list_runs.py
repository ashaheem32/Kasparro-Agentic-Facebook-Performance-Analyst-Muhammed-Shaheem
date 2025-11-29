#!/usr/bin/env python3
"""
Utility to list all past analysis runs
"""
import sys
from pathlib import Path
from datetime import datetime
import json

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

ROOT = Path(__file__).parent.parent.parent
REPORTS_DIR = ROOT / "reports"
LOGS_DIR = ROOT / "logs"


def parse_timestamp(ts_str):
    """Convert timestamp string to datetime"""
    try:
        return datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
    except ValueError:
        return None


def list_runs():
    """List all analysis runs with details"""
    if not REPORTS_DIR.exists():
        print("No reports directory found.")
        return

    # Get all timestamped directories
    runs = []
    for item in REPORTS_DIR.iterdir():
        if item.is_dir() and item.name != "latest":
            dt = parse_timestamp(item.name)
            if dt:
                runs.append((item.name, dt, item))

    if not runs:
        print("No analysis runs found.")
        return

    # Sort by timestamp (newest first)
    runs.sort(key=lambda x: x[1], reverse=True)

    print(f"\n{'='*80}")
    print(f"Found {len(runs)} analysis run(s):")
    print(f"{'='*80}\n")

    for idx, (timestamp, dt, run_dir) in enumerate(runs, 1):
        # Check if this is the latest
        latest_link = REPORTS_DIR / "latest"
        is_latest = latest_link.exists() and latest_link.resolve() == run_dir

        # Format datetime
        formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")

        print(f"{idx}. Run ID: {timestamp}")
        print(f"   Time: {formatted_time}{' [LATEST]' if is_latest else ''}")

        # Try to read plan to get query
        log_dir = LOGS_DIR / timestamp
        plan_file = log_dir / "plan.json"
        if plan_file.exists():
            try:
                with open(plan_file) as f:
                    plan = json.load(f)
                    query = plan.get("query_summary", "N/A")
                    print(f"   Query: \"{query}\"")
            except Exception:
                pass

        # List files
        files = list(run_dir.glob("*.json")) + list(run_dir.glob("*.md"))
        print(f"   Files: {', '.join(f.name for f in files)}")
        print(f"   Path: {run_dir}")
        print()

    print(f"{'='*80}")
    print(f"\nTo view latest run: cat {REPORTS_DIR / 'latest' / 'report.md'}")
    print(f"To view specific run: cat {REPORTS_DIR / '<timestamp>' / 'report.md'}")
    print(f"{'='*80}\n")


if __name__ == "__main__":
    list_runs()
