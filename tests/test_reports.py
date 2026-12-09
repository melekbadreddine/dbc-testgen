import csv
import json
from pathlib import Path

from dbc_testgen.models import ProposedTestCase, ReviewResult
from dbc_testgen.reports import write_reports


def make_review_result() -> ReviewResult:
    return ReviewResult(
        test_cases=[
            ProposedTestCase(
                case_id="TC-01",
                message_name="ExampleMessage",
                signal_name="Speed",
                category="boundary",
                input_value=250,
                value_domain="raw",
                expected_result="Decoder handles the supplied value.",
                rationale="Checks a parsed signal boundary.",
            )
        ],
        findings=["Boundary coverage reviewed."],
        review_summary="One proposed case reviewed.",
    )


def test_write_reports_exports_reviewed_cases(tmp_path: Path) -> None:
    json_path, csv_path = write_reports(make_review_result(), tmp_path / "output")

    document = json.loads(json_path.read_text(encoding="utf-8"))
    assert document["test_cases"][0]["status"] == "proposed"
    assert document["findings"] == ["Boundary coverage reviewed."]
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        rows = list(csv.DictReader(csv_file))
    assert len(rows) == 1
    assert rows[0]["value_domain"] == "raw"
    assert rows[0]["review_summary"] == "One proposed case reviewed."
    assert rows[0]["review_findings"] == "Boundary coverage reviewed."


def test_write_reports_creates_csv_header_for_no_cases(tmp_path: Path) -> None:
    result = ReviewResult(
        test_cases=[], findings=["No cases returned."], review_summary="Empty."
    )

    _, csv_path = write_reports(result, tmp_path)

    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        assert list(csv.DictReader(csv_file)) == []
    assert "No cases returned." in (tmp_path / "test_cases.json").read_text(encoding="utf-8")
