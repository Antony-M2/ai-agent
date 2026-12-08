"""Crypto & FX Investment Research Crew - market-data analyst -> risk analyst -> typed MarketSnapshot (non-advisory)."""

from __future__ import annotations

from typing import Any

from crewai import Agent, Crew, Process, Task
from pydantic import BaseModel, Field

from agentkit import get_llm_config
from agentkit.adapters import litellm_based as lb
from agentkit.tools import (
    get_crypto_prices,
    get_exchange_rates,
    get_historical_rates,
    get_world_bank_indicator,
    search_crypto,
    top_cryptocurrencies,
)

AGENT = "investment-research-crew"
EXAMPLE = "bitcoin, ethereum, solana in EUR"


class AssetView(BaseModel):
    asset: str
    price: float
    currency: str
    change_24h_pct: float | None = None
    market_cap: float | None = None
    observation: str = Field(description="One factual observation, no recommendation")


class MarketSnapshot(BaseModel):
    as_of: str
    assets: list[AssetView]
    fx_context: str = Field(description="Relevant FX moves (ECB rates) over the last ~30 days, with numbers")
    macro_context: str = Field(description="Inflation / growth context from the World Bank, with years")
    key_risks: list[str]
    disclaimer: str = "For information only - not investment advice."


def config() -> Any:
    return get_llm_config(AGENT, default_tier="fast")


def build(llm: Any = None) -> Crew:
    llm = llm or lb.crewai_llm(config())
    data_analyst = Agent(
        role="Market Data Analyst", llm=llm, max_iter=8, verbose=False,
        goal="Collect accurate live prices and FX data for: {request}",
        backstory="A quant who double-checks coin ids and always records the data timestamp.",
        tools=lb.crewai_tools(search_crypto, get_crypto_prices, top_cryptocurrencies, get_exchange_rates,
                              get_historical_rates),
    )
    risk_analyst = Agent(
        role="Risk Analyst", llm=llm, max_iter=6, verbose=False,
        goal="Summarise market context and risks without giving advice",
        backstory="A compliance-minded analyst: factual, balanced, never tells anyone to buy or sell.",
        tools=lb.crewai_tools(get_world_bank_indicator),
    )
    collect = Task(agent=data_analyst, description="For '{request}': resolve CoinGecko ids, fetch prices/24h change/"
                   "market cap in the requested currency, and the last 30 days of USD->quote-currency ECB rates.",
                   expected_output="A data table with values and timestamps, plus the FX range (first/last/min/max).")
    snapshot = Task(agent=risk_analyst, context=[collect], output_pydantic=MarketSnapshot,
                    description="Build the market snapshot from the data: per-asset observations, FX context, macro "
                                "context (inflation for the euro area code EMU or the relevant country), key risks.",
                    expected_output="A MarketSnapshot JSON object.")
    return Crew(agents=[data_analyst, risk_analyst], tasks=[collect, snapshot], process=Process.sequential,
                verbose=False, tracing=False)


def run(prompt: str) -> MarketSnapshot | str:
    result = lb.crewai_kickoff(config(), build, {"request": prompt})
    return result.pydantic or result.raw
