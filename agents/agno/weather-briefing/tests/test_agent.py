import pytest

from weather_briefing.agent import build, memories, run


def test_build(dummy_key):
    assert build() is not None


@pytest.mark.llm
def test_memory_across_sessions(monkeypatch):
    monkeypatch.setenv("WEATHER_USER_ID", "pytest-user")
    run("Remember: I live in Chennai, India.")
    assert any("chennai" in m.lower() for m in memories())
    assert run("Do I need an umbrella tomorrow?").strip()
