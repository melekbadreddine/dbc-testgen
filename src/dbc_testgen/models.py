"""Validated representations of DBC facts and proposed QA test cases."""

from typing import Literal

from pydantic import BaseModel, ConfigDict


class ParsedSignal(BaseModel):
    """DBC-derived definition of one CAN signal."""

    model_config = ConfigDict(frozen=True)

    name: str
    start_bit: int
    length: int
    is_signed: bool
    raw_minimum: int
    raw_maximum: int
    scale: float
    offset: float
    physical_minimum: float | None = None
    physical_maximum: float | None = None
    unit: str | None = None
    raw_choices: dict[int, str] | None = None


class ParsedMessage(BaseModel):
    """DBC-derived definition of one CAN message and its signals."""

    model_config = ConfigDict(frozen=True)

    name: str
    frame_id: int
    length: int
    signals: tuple[ParsedSignal, ...]


class ProposedTestCase(BaseModel):
    """AI-proposed test scenario with its input value domain made explicit."""

    model_config = ConfigDict(extra="forbid")

    case_id: str
    status: Literal["proposed"] = "proposed"
    message_name: str
    signal_name: str
    category: Literal["normal", "boundary", "invalid"]
    input_value: int | float | str | None
    value_domain: Literal["raw", "physical", "not_applicable"]
    expected_result: str
    rationale: str


class GeneratedTestCases(BaseModel):
    """Structured output from the Test Engineer agent."""

    model_config = ConfigDict(extra="forbid")

    test_cases: list[ProposedTestCase]


class ReviewResult(BaseModel):
    """QA review and the final reviewed set of proposed test scenarios."""

    model_config = ConfigDict(extra="forbid")

    test_cases: list[ProposedTestCase]
    findings: list[str]
    review_summary: str
