#!/usr/bin/env python3
"""
F0tron - AI-powered Pre-Market Stock Analysis

Main execution script for running the complete analysis workflow.

Usage:
    python scripts/run_analysis.py [options]

Options:
    --limit N           Number of stocks to analyze (default: 20)
    --no-sheets         Skip Google Sheets export
    --no-json           Skip JSON export
    --debug             Enable debug logging
"""

import sys
import argparse
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.core.workflow import F0tronWorkflow
from src.utils.logger import setup_logging
from src.utils.config import get_config


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="F0tron - AI-powered Pre-Market Stock Analysis"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=20,
        help="Number of top gainers to analyze (default: 20)",
    )

    parser.add_argument(
        "--no-sheets",
        action="store_true",
        help="Skip Google Sheets export",
    )

    parser.add_argument(
        "--no-json",
        action="store_true",
        help="Skip JSON export",
    )

    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging",
    )

    return parser.parse_args()


def main():
    """Main execution function."""
    args = parse_args()

    # Setup logging
    config = get_config()
    log_level = "DEBUG" if args.debug else config.log_level
    setup_logging(level=log_level, log_file=config.log_file)

    print("=" * 70)
    print("F0tron - AI-Powered Pre-Market Stock Analysis")
    print("=" * 70)
    print(f"Analyzing top {args.limit} pre-market gainers...")
    print()

    try:
        # Initialize workflow
        workflow = F0tronWorkflow()

        # Run analysis
        result = workflow.run(
            limit=args.limit,
            export_to_sheets=not args.no_sheets,
            export_to_json=not args.no_json,
        )

        # Print summary
        print()
        print("=" * 70)
        print("ANALYSIS COMPLETE")
        print("=" * 70)
        print(f"Total analyzed: {result.total_analyzed}")
        print(f"Successful: {result.successful}")
        print(f"Failed: {result.failed}")
        print(f"Execution time: {result.execution_time_seconds:.1f}s")
        print()

        if result.results:
            print("TOP 10 RANKED STOCKS:")
            print("-" * 70)
            print(f"{'Rank':<6} {'Ticker':<8} {'Price':<10} {'PM %':<10} {'Score':<8} {'Rec':<12}")
            print("-" * 70)

            for r in result.results[:10]:
                rank = r.ranking.rank if r.ranking else "-"
                ticker = r.stock.ticker
                price = f"${r.stock.current_price:.2f}"
                pm_change = f"{r.stock.premarket_change_pct:+.2f}%" if r.stock.premarket_change_pct else "-"
                score = f"{r.ranking.total_score:.1f}" if r.ranking else "-"
                rec = r.recommendation.value.upper()

                print(f"{rank:<6} {ticker:<8} {price:<10} {pm_change:<10} {score:<8} {rec:<12}")

            print("=" * 70)

        return 0

    except KeyboardInterrupt:
        print("\nAnalysis interrupted by user")
        return 1

    except Exception as e:
        print(f"\nERROR: {e}")
        if args.debug:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
