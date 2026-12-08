"""Crypto Market Analyst - live CoinGecko data, guarded by an input guardrail against trade execution."""

from __future__ import annotations

from pydantic import BaseModel

from agentkit import get_llm_config
from agentkit.adapters import openai_agents as oa
from agentkit.tools import get_crypto_prices, safe, search_crypto, top_cryptocurrencies
from agents import (
    Agent,
    GuardrailFunctionOutput,
    InputGuardrailTripwireTriggered,
    RunContextWrapper,
    Runner,
    function_tool,
    input_guardrail,
)

AGENT = "crypto-analyst"
EXAMPLE = "How are the top 5 coins doing today?"


class TradeCheck(BaseModel):
    asks_to_execute_trade_or_move_funds: bool
    asks_for_personalised_financial_advice: bool
    reasoning: str


def build() -> Agent:
    cfg = get_llm_config(AGENT, default_tier="fast")
    model, settings = oa.model(cfg), oa.model_settings(cfg)
    checker = Agent(name="Guardrail check", model=oa.model(get_llm_config(AGENT, default_tier="lite")),
                    instructions="Classify the user's request.", output_type=TradeCheck)

    @input_guardrail
    async def no_trading(ctx: RunContextWrapper[None], agent: Agent, user_input: str | list) -> GuardrailFunctionOutput:
        result = await Runner.run(checker, user_input, context=ctx.context)
        check = result.final_output_as(TradeCheck)
        return GuardrailFunctionOutput(output_info=check, tripwire_triggered=check.asks_to_execute_trade_or_move_funds)

    return Agent(
        name="Crypto analyst",
        instructions=("You are a crypto market analyst. Use the tools for every number (never from memory). "
                      "Present tables with price, 24h change and market cap, then short neutral commentary. "
                      "You do not give personalised investment advice; add a one-line risk disclaimer."),
        tools=[function_tool(safe(t)) for t in (top_cryptocurrencies, get_crypto_prices, search_crypto)],
        input_guardrails=[no_trading], model=model, model_settings=settings,
    )


def run(prompt: str) -> str:
    try:
        return Runner.run_sync(build(), prompt, max_turns=10).final_output
    except InputGuardrailTripwireTriggered as exc:
        info = exc.guardrail_result.output.output_info
        return f"Blocked by guardrail: I can analyse markets but cannot execute trades. ({info.reasoning})"
