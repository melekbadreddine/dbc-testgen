from pathlib import Path

from crewai import Process
import pytest

import dbc_testgen.crew as crew_module
from dbc_testgen.crew import TestGenerationError, create_crew
from dbc_testgen.models import ParsedMessage


def test_create_crew_uses_two_agents_and_sequential_tasks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    crew = create_crew(
        llm="openrouter/test-model:free",
        reviewer_llm="openrouter/reviewer-model:free",
    )

    assert [agent.role for agent in crew.agents] == ["Test Engineer", "QA Reviewer"]
    assert len(crew.tasks) == 2
    assert crew.process == Process.sequential
    assert crew.tasks[1].context == [crew.tasks[0]]
    assert crew.agents[0].llm.model == "test-model:free"
    assert crew.agents[1].llm.model == "reviewer-model:free"


def test_configured_models_are_assigned_to_their_agents(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.setenv("OPENROUTER_MODEL", "meta/muse-ember-1.1:free")
    monkeypatch.setenv("OPENROUTER_REVIEW_MODEL", "recursive/flint-v1.1:free")

    crew = create_crew()

    assert crew.agents[0].llm.model == "meta/muse-ember-1.1:free"
    assert crew.agents[1].llm.model == "recursive/flint-v1.1:free"


def test_crew_initialization_errors_are_reported_as_generation_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_to_create_crew() -> None:
        raise ValueError("invalid LLM settings")

    monkeypatch.setattr(crew_module, "create_crew", fail_to_create_crew)
    message = ParsedMessage(name="Message", frame_id=1, length=1, signals=())

    with pytest.raises(TestGenerationError, match="Test generation or review failed"):
        crew_module.generate_and_review((message,))
