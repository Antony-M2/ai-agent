"""Framework adapters.

Every function takes an :class:`~agentkit.config.LLMConfig` and returns the model object that
the target framework expects. Framework packages are imported lazily, so an agent only needs
the framework it actually uses installed.
"""

from agentkit.adapters.common import gemini_thinking_budget, openai_reasoning_effort

__all__ = ["gemini_thinking_budget", "openai_reasoning_effort"]
