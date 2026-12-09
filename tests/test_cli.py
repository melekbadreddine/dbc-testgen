from pathlib import Path

import pytest

from dbc_testgen import cli
from dbc_testgen.models import ParsedMessage, ReviewResult


def test_cli_parses_runs_review_and_exports(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls: dict[str, object] = {}
    result = ReviewResult(test_cases=[], findings=[], review_summary="No cases.")

    def fake_parse(path: Path) -> tuple[ParsedMessage, ...]:
        calls["dbc_path"] = path
        return ()

    def fake_generate(messages: tuple[ParsedMessage, ...]) -> ReviewResult:
        calls["messages"] = messages
        return result

    def fake_write(review: ReviewResult, output_dir: Path) -> tuple[Path, Path]:
        calls["result"] = review
        calls["output_dir"] = output_dir
        return output_dir / "test_cases.json", output_dir / "test_cases.csv"

    monkeypatch.setattr(cli, "parse_dbc", fake_parse)
    monkeypatch.setattr(cli, "generate_and_review", fake_generate)
    monkeypatch.setattr(cli, "write_reports", fake_write)

    exit_code = cli.main(["input.dbc", "--output-dir", str(tmp_path)])

    assert exit_code == 0
    assert calls["dbc_path"] == Path("input.dbc")
    assert calls["result"] is result
    assert calls["output_dir"] == tmp_path
