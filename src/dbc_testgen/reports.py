"""Write reviewed test cases as JSON and CSV reports."""

import csv
import json
from pathlib import Path

from .models import ReviewResult

CSV_FIELDS = (
    "case_id",
    "status",
    "message_name",
    "signal_name",
    "category",
    "input_value",
    "value_domain",
    "expected_result",
    "rationale",
    "review_findings",
    "review_summary",
)


class ReportExportError(OSError):
    """Raised when the JSON or CSV report cannot be written."""


def write_reports(result: ReviewResult, output_dir: str | Path) -> tuple[Path, Path]:
    """Write the full review to JSON and test-case rows to CSV."""
    directory = Path(output_dir)
    json_path = directory / "test_cases.json"
    csv_path = directory / "test_cases.csv"
    try:
        directory.mkdir(parents=True, exist_ok=True)
        json_path.write_text(
            json.dumps(
                result.model_dump(mode="json"), ensure_ascii=False, indent=2
            )
            + "\n",
            encoding="utf-8",
        )
        with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for case in result.test_cases:
                writer.writerow(
                    {
                        **case.model_dump(mode="json"),
                        "review_findings": "; ".join(result.findings),
                        "review_summary": result.review_summary,
                    }
                )
    except (OSError, TypeError, ValueError) as exc:
        raise ReportExportError(f"Could not write reports to '{directory}': {exc}") from exc
    return json_path, csv_path
