"""Personal Finance Assistant - Agno Agent with live FX + crypto tools, SQLite chat history and fallback models."""

from __future__ import annotations

import uuid
from pathlib import Path

from agno.agent import Agent
from agno.db.sqlite import SqliteDb

from agentkit import get_llm_config
from agentkit.adapters import agno as ag
from agentkit.tools import (
    convert_currency,
    get_crypto_prices,
    get_exchange_rates,
    safe_tools,
    search_crypto,
    top_cryptocurrencies,
)

AGENT = "finance-agent"
EXAMPLE = "I have 1000 GBP. What is it in EUR and how much bitcoin would that buy?"
DB = Path(__file__).resolve().parents[2] / ".data" / "agno.db"


def build(session_id: str | None = None) -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    DB.parent.mkdir(parents=True, exist_ok=True)
    return Agent(
        name="Finance Assistant", **ag.agent_kwargs(cfg),
        tools=safe_tools(convert_currency, get_exchange_rates, get_crypto_prices, search_crypto, top_cryptocurrencies),
        db=SqliteDb(db_file=str(DB)), session_id=session_id or str(uuid.uuid4()),
        add_history_to_context=True, num_history_runs=5, add_datetime_to_context=True, markdown=True,
        instructions=["Answer money questions with live data only: ECB FX rates (Frankfurter) and CoinGecko.",
                      "Show the rate, its date and the arithmetic. Use CoinGecko ids (search_crypto if unsure).",
                      "Add a one-line reminder that crypto is volatile and this is not financial advice."],
    )


def run(prompt: str, session_id: str | None = None) -> str:
    return build(session_id).run(prompt).content
