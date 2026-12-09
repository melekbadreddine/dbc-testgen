import pytest
from pydantic import ValidationError

from dbc_testgen.models import GeneratedTestCases, ProposedTestCase, ReviewResult


def valid_case() -> dict[str, object]:
    return {
        "case_id": "TC-01",
        "message_name": "ExampleMessage",
        "signal_name": "Speed",
        "category": "boundary",
        "input_value": 250,
        "value_domain": "raw",
        "expected_result": "The decoder accepts the representable raw value.",
        "rationale": "Checks a boundary value supported by the signal definition.",
    }


def test_test_case_requires_explicit_value_domain() -> None:
    case = ProposedTestCase.model_validate(valid_case())

    assert case.value_domain == "raw"


def test_test_case_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        ProposedTestCase.model_validate({**valid_case(), "invented_scale": 2})


def test_review_result_contains_validated_cases() -> None:
    result = ReviewResult.model_validate(
        {
            "test_cases": [valid_case()],
            "findings": ["Boundary range checked against parsed facts."],
            "review_summary": "One proposed case reviewed.",
        }
    )

    assert isinstance(result.test_cases[0], ProposedTestCase)
    assert GeneratedTestCases(test_cases=result.test_cases).test_cases
