import os

import pytest


@pytest.fixture
def dummy_key(monkeypatch):
    """Lets offline tests build model objects without a real key."""
    for name in ("GEMINI_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GROQ_API_KEY", "XAI_API_KEY"):
        if not os.environ.get(name):
            monkeypatch.setenv(name, "test-key")
