#!/usr/bin/env python3
"""
Kasparro Agentic FB Analyst - Main Application Entry Point

This is the primary interface for running Facebook Ads analysis.

Usage:
    python app.py                          # Interactive mode
    python app.py "Your query"             # Direct query
    python app.py --list                   # List past runs
    python app.py --compare N              # Compare N recent runs
    python app.py --help                   # Show help
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.run import main as run_analysis
from src.utils.list_runs import list_runs
from src.utils.compare_runs import compare_recent_runs


def print_banner():
    """Print application banner"""
    print("\n" + "="*80)
    print("  KASPARRO AGENTIC FACEBOOK PERFORMANCE ANALYST")
    print("  AI-Powered Marketing Analytics with Multi-Agent System")
    print("="*80 + "\n")


def print_help():
    """Print help information"""
    print_banner()
    print("USAGE:")
    print("  python app.py                          # Interactive mode")
    print("  python app.py \"Your analysis query\"    # Direct query")
    print("  python app.py --list                   # List all past runs")
    print("  python app.py --compare N              # Compare N recent runs")
    print("  python app.py --help                   # Show this help")
    print("\nEXAMPLE QUERIES:")
    print("  python app.py \"Analyze ROAS drop\"")
    print("  python app.py \"Why is CTR declining?\"")
    print("  python app.py \"Optimize budget allocation\"")
    print("  python app.py \"Compare creative performance\"")
    print("  python app.py \"Identify audience targeting issues\"")
    print("\nQUERY TYPES SUPPORTED:")
    print("  • ROAS Analysis       - Diagnose revenue/spend issues")
    print("  • CTR Analysis        - Identify click-through problems")
    print("  • Budget Optimization - Find spending inefficiencies")
    print("  • Creative Analysis   - Compare ad creative performance")
    print("  • Audience Targeting  - Detect audience issues")
    print("  • Campaign Comparison - Compare campaign performance")
    print("\nFEATURES:")
    print("  ✓ Query-specific analysis (different queries → different insights)")
    print("  ✓ Statistical validation (z-tests, chi-square)")
    print("  ✓ Creative recommendations with A/B test plans")
    print("  ✓ Timestamped reports for historical tracking")
    print("  ✓ Automatic retry logic for low-confidence results")
    print("  ✓ Full traceability with detailed logs")
    print("\nOUTPUTS:")
    print("  reports/<timestamp>/insights.json    - Structured insights")
    print("  reports/<timestamp>/creatives.json   - Creative recommendations")
    print("  reports/<timestamp>/report.md        - Human-readable report")
    print("  reports/latest/                      - Symlink to most recent")
    print("  logs/<timestamp>/                    - Detailed execution logs")
    print("\nCONFIGURATION:")
    print("  Edit config/config.yaml to adjust:")
    print("  - Data source (use_sample_data: true/false)")
    print("  - Confidence thresholds (confidence_min: 0.6)")
    print("  - Retry limits (retry_max: 2)")
    print("  - Timestamped outputs (use_timestamps: true/false)")
    print("\nMORE INFO:")
    print("  Documentation: README.md")
    print("  Architecture: agent_graph.md")
    print("  Data Schema: data/README.md")
    print("  Test Results: TEST_RESULTS.md")
    print("="*80 + "\n")


def interactive_mode():
    """Run in interactive mode"""
    print_banner()
    print("INTERACTIVE MODE")
    print("-" * 80)
    print("\nAsk me anything about your Facebook Ads performance!")
    print("(Type 'exit' or 'quit' to stop, 'help' for examples)\n")

    while True:
        try:
            query = input("Your question: ").strip()

            if not query:
                continue

            if query.lower() in ['exit', 'quit', 'q']:
                print("\n✓ Thank you for using Kasparro Agentic FB Analyst!\n")
                break

            if query.lower() in ['help', 'h', '?']:
                print("\nEXAMPLE QUESTIONS:")
                print("  • Why is my ROAS dropping?")
                print("  • Which creatives are underperforming?")
                print("  • How can I optimize my budget?")
                print("  • What audience segments need attention?")
                print("  • Compare performance across campaigns")
                print("  • Identify creative fatigue issues")
                print()
                continue

            if query.lower() == 'list':
                print()
                list_runs()
                continue

            if query.lower().startswith('compare'):
                try:
                    parts = query.split()
                    n = int(parts[1]) if len(parts) > 1 else 5
                    print()
                    compare_recent_runs(n)
                except (ValueError, IndexError):
                    print("\n✗ Invalid format. Use: compare 5\n")
                continue

            # Run the analysis
            print()
            run_analysis(query)
            print()

        except KeyboardInterrupt:
            print("\n\n✓ Analysis interrupted. Goodbye!\n")
            break
        except Exception as e:
            print(f"\n✗ Error: {e}\n")
            print("Try a different query or type 'help' for examples.\n")


def main():
    """Main application entry point"""

    # No arguments - interactive mode
    if len(sys.argv) == 1:
        interactive_mode()
        return

    # Handle flags
    arg = sys.argv[1]

    if arg in ['--help', '-h', 'help']:
        print_help()
        return

    if arg in ['--list', '-l', 'list']:
        print_banner()
        list_runs()
        return

    if arg in ['--compare', '-c', 'compare']:
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
        print_banner()
        compare_recent_runs(n)
        return

    # Direct query mode
    query = arg
    print_banner()
    print(f"Query: \"{query}\"\n")
    run_analysis(query)


if __name__ == "__main__":
    main()
