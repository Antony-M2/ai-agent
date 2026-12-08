"""agentkit - the common driver every agent in this repository uses.

* :func:`get_llm_config` resolves provider / model / tier / sampling settings from env vars.
* ``agentkit.adapters.<framework>`` turns that config into the framework's model object.
* ``agentkit.tools`` holds real-world tools (public APIs) shared by all agents.
"""

from agentkit.config import (
    CATALOG,
    LLMConfig,
    MissingAPIKeyError,
    Provider,
    Reasoning,
    Tier,
    env,
    export_provider_env,
    get_llm_config,
)
from agentkit.llm import complete

__all__ = [
    "CATALOG", "LLMConfig", "MissingAPIKeyError", "Provider", "Reasoning", "Tier", "complete", "env",
    "export_provider_env", "get_llm_config",
]
__version__ = "1.0.0"
