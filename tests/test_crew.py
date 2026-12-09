from pathlib import Path

from crewai import Process
import pytest

from dbc_testgen.crew import create_crew


def test_create_crew_uses_two_agents_and_sequential_tasks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    crew = create_crew(llm="openrouter/test-model:free")

    assert [agent.role for agent in crew.agents] == ["Test Engineer", "QA Reviewer"]
    assert len(crew.tasks) == 2
    assert crew.process == Process.sequential
    assert crew.tasks[1].context == [crew.tasks[0]]
