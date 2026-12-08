"""FX & Macro Function Agent - a LlamaIndex FunctionAgent (AgentWorkflow) over ECB FX rates and World Bank data."""

from __future__ import annotations

import asyncio

from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.tools import FunctionTool

from agentkit import get_llm_config
from agentkit.adapters import llamaindex as li
from agentkit.tools import (
    convert_currency,
    current_time,
    get_exchange_rates,
    get_historical_rates,
    get_world_bank_indicator,
    safe_tools,
)

AGENT = "finance-function-agent"
EXAMPLE = "How much is 2500 USD in INR today, and how did INR move vs USD over the last 30 days?"


def build() -> FunctionAgent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    tools = [FunctionTool.from_defaults(fn=fn) for fn in safe_tools(
        convert_currency, get_exchange_rates, get_historical_rates, get_world_bank_indicator, current_time)]
    return FunctionAgent(
        name=AGENT, llm=li.llm(cfg), tools=tools,
        system_prompt=("You are an FX and macro analyst. Use current_time to know today's date before asking for "
                       "historical ranges. Rates come from the ECB via Frankfurter (business days only). Show the "
                       "numbers you used (first/last/min/max, % change) and add macro context (inflation, GDP "
                       "growth) from the World Bank when relevant. Never invent numbers."),
    )


async def arun(prompt: str) -> str:
    return str(await build().run(user_msg=prompt))


def run(prompt: str) -> str:
    return asyncio.run(arun(prompt))
