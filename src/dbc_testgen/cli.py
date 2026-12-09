"""Command-line interface for DBC TestGen."""

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .crew import TestGenerationError, generate_and_review
from .parser import DbcParseError, parse_dbc
from .reports import ReportExportError, write_reports


def build_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="dbc-testgen",
        description="Generate reviewed proposed QA test cases from a CAN DBC file.",
    )
    parser.add_argument("dbc_file", type=Path, help="Path to the input DBC file")
    parser.add_argument(
        "--output-dir",
        "-o",
        type=Path,
        default=Path("reports"),
        help="Directory for test_cases.json and test_cases.csv (default: reports)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Parse a DBC file, run the agents, and write both reports."""
    args = build_parser().parse_args(argv)
    try:
        messages = parse_dbc(args.dbc_file)
        review = generate_and_review(messages)
        json_path, csv_path = write_reports(review, args.output_dir)
    except (DbcParseError, TestGenerationError, ReportExportError) as exc:
        print(f"dbc-testgen: error: {exc}", file=sys.stderr)
        return 1
    print(f"JSON report: {json_path}")
    print(f"CSV report: {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
