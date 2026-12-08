import pytest

from agentkit.config import Provider, Reasoning, Tier, get_llm_config


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # no .env discovery
    monkeypatch.setenv("AGENTKIT_ENV_FILE", str(tmp_path / "missing.env"))
    import os

    for name in list(os.environ):
        if name.startswith("LLM_") or name.endswith("_LLM_MODEL") or name.endswith("_API_KEY"):
            monkeypatch.delenv(name, raising=False)
    from agentkit import config

    config._load_dotenv_values.cache_clear()


def test_defaults_gemini_fast():
    cfg = get_llm_config()
    assert cfg.provider is Provider.GEMINI and cfg.tier is Tier.FAST
    assert cfg.model == "gemini-3.5-flash"
    assert cfg.model not in cfg.fallback_models


def test_global_env(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "anthropic")
    monkeypatch.setenv("LLM_TIER", "reasoning")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k")
    cfg = get_llm_config()
    assert (cfg.provider, cfg.model, cfg.api_key) == (Provider.ANTHROPIC, "claude-opus-5-5", "k")
    assert cfg.litellm_model == "anthropic/claude-opus-5-5"


def test_agent_tier_default_only_when_not_set(monkeypatch):
    assert get_llm_config("x", default_tier="lite").model == "gemini-3.5-flash-lite"
    monkeypatch.setenv("LLM_TIER", "balanced")
    assert get_llm_config("x", default_tier="lite").tier is Tier.BALANCED


def test_per_agent_override_beats_global(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "gemini-2.5-flash")
    monkeypatch.setenv("SQL_ANALYST_LLM_PROVIDER", "groq")
    monkeypatch.setenv("SQL_ANALYST_LLM_TEMPERATURE", "0.1")
    cfg = get_llm_config("sql-analyst")
    assert cfg.provider is Provider.GROQ
    assert cfg.model == "openai/gpt-oss-120b"  # global LLM_MODEL belongs to the global provider
    assert cfg.temperature == 0.1
    assert get_llm_config("other").model == "gemini-2.5-flash"


def test_kwargs_win_and_fallback_csv(monkeypatch):
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "a, b")
    cfg = get_llm_config(model="m", reasoning="high")
    assert cfg.model == "m" and cfg.fallback_models == ("a", "b") and cfg.reasoning is Reasoning.HIGH


def test_dotenv_file(monkeypatch, tmp_path):
    env_file = tmp_path / "custom.env"
    env_file.write_text("LLM_PROVIDER=xai\nXAI_API_KEY='secret'\n")
    monkeypatch.setenv("AGENTKIT_ENV_FILE", str(env_file))
    from agentkit import config

    config._load_dotenv_values.cache_clear()
    cfg = get_llm_config()
    assert cfg.provider is Provider.XAI and cfg.api_key == "secret"
    assert cfg.base_url == "https://api.x.ai/v1"


def test_missing_key_message():
    from agentkit.config import MissingAPIKeyError

    with pytest.raises(MissingAPIKeyError, match="GEMINI_API_KEY"):
        get_llm_config().require_key()
