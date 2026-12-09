"""Two-agent sequential test generation and review using OpenRouter."""

import json
import os

from crewai import Agent, Crew, Process, Task
from crewai.llm import LLM
from dotenv import load_dotenv

from .models import GeneratedTestCases, ParsedMessage, ReviewResult

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


class TestGenerationError(RuntimeError):
    """Raised when configuration or structured agent output is invalid."""


def _openrouter_llm(
    model: str | None = None, setting_name: str = "OPENROUTER_MODEL"
) -> LLM:
    """Build an OpenRouter LLM client from environment configuration."""
    load_dotenv()
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = model or os.getenv(setting_name)
    if not api_key:
        raise TestGenerationError("OPENROUTER_API_KEY is not configured.")
    if not model:
        raise TestGenerationError(f"{setting_name} is not configured.")
    if not model.endswith(":free"):
        raise TestGenerationError(
            f"{setting_name} must name an OpenRouter free model ending in ':free'."
        )
    model_name = model if model.startswith("openrouter/") else f"openrouter/{model}"
    return LLM(model=model_name, api_key=api_key, base_url=OPENROUTER_BASE_URL)


def create_crew(
    llm: LLM | str | None = None,
    reviewer_llm: LLM | str | None = None,
) -> Crew:
    """Create the sequential crew, allowing a separate optional reviewer model."""
    load_dotenv()
    if llm is not None:
        configured_llm = llm
        configured_reviewer_llm = reviewer_llm or configured_llm
    else:
        configured_llm = _openrouter_llm()
        if reviewer_llm is not None:
            configured_reviewer_llm = reviewer_llm
        elif os.getenv("OPENROUTER_REVIEW_MODEL"):
            configured_reviewer_llm = _openrouter_llm(
                setting_name="OPENROUTER_REVIEW_MODEL"
            )
        else:
            configured_reviewer_llm = configured_llm
    test_engineer = Agent(
        role="Test Engineer",
        goal="Generate DBC-supported proposed QA scenarios for each relevant signal.",
        backstory=(
            "You are a careful automotive software test engineer. You distinguish raw "
            "from physical values and use raw_minimum/raw_maximum only as raw bounds. "
            "Use physical_minimum/physical_maximum only as physical bounds. Never "
            "invent message, signal, scaling, offset, or range facts."
        ),
        llm=configured_llm,
        allow_delegation=False,
        verbose=False,
    )
    qa_reviewer = Agent(
        role="QA Reviewer",
        goal="Review the proposed cases for DBC support, coverage, and consistency.",
        backstory=(
            "You are a skeptical QA reviewer. Flag unsupported assumptions, missing "
            "boundary coverage, invalid value domain labels, and inconsistencies. "
            "Keep generated test scenarios clearly marked as proposals."
        ),
        llm=configured_reviewer_llm,
        allow_delegation=False,
        verbose=False,
    )
    generation_task = Task(
        description=(
            "Using only the parsed DBC data below, produce structured proposed test "
            "cases for the signals. Include normal, applicable boundary, and invalid "
            "scenarios. Do not invent DBC facts or imply that a proposed case is a "
            "validated automotive test. Raw and physical input values must be "
            "distinguished. The raw representable bounds and physical DBC bounds "
            "are separate. If physical bounds or choice constraints are absent, do "
            "not invent them or claim DBC evidence for application-level invalid "
            "behavior. Parsed DBC data (JSON): {dbc_messages}"
        ),
        expected_output=(
            "A GeneratedTestCases object with a test_cases list. Each case has case_id, "
            "message_name, signal_name, category, input_value, value_domain, "
            "expected_result, and rationale."
        ),
        agent=test_engineer,
        output_pydantic=GeneratedTestCases,
    )
    review_task = Task(
        description=(
            "Review the Test Engineer's proposed test cases against the DBC data "
            "below and the preceding task's proposed cases. Verify each message and "
            "signal, value domain, supported bounds, and coverage. Remove or correct "
            "unsupported cases, report missing coverage and unresolved concerns "
            "in findings, and return the revised proposed cases. Parsed DBC data (JSON): "
            "{dbc_messages}. Do not claim these tests are validated against a "
            "vehicle or ECU."
        ),
        expected_output=(
            "A ReviewResult with reviewed test_cases, findings, and a concise "
            "review_summary."
        ),
        agent=qa_reviewer,
        context=[generation_task],
        output_pydantic=ReviewResult,
    )
    return Crew(
        agents=[test_engineer, qa_reviewer],
        tasks=[generation_task, review_task],
        process=Process.sequential,
        verbose=False,
    )


def generate_and_review(messages: tuple[ParsedMessage, ...]) -> ReviewResult:
    """Generate and review proposed cases for already parsed DBC messages."""
    if not messages:
        raise TestGenerationError("The DBC contains no messages to analyze.")
    try:
        crew = create_crew()
        output = crew.kickoff(
            inputs={
                "dbc_messages": json.dumps(
                    [message.model_dump(mode="json") for message in messages],
                    ensure_ascii=False,
                )
            }
        )
        if isinstance(output.pydantic, ReviewResult):
            return output.pydantic
        if output.pydantic is None:
            raise TestGenerationError("CrewAI returned no structured review result.")
        return ReviewResult.model_validate(output.pydantic)
    except TestGenerationError:
        raise
    except Exception as exc:
        raise TestGenerationError(f"Test generation or review failed: {exc}") from exc
