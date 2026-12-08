"""Drug Information Assistant - openFDA label + adverse-event data summarised into a typed DrugSummary."""

from __future__ import annotations

from pydantic import BaseModel, Field
from pydantic_ai import Agent

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from agentkit.tools import get_drug_label, safe_tools, top_adverse_reactions
from agentkit.tools.health import DISCLAIMER

AGENT = "drug-info"
EXAMPLE = "metformin"


class DrugSummary(BaseModel):
    drug: str
    brand_names: list[str] = []
    used_for: list[str] = Field(description="Approved indications in plain language")
    how_taken: str = Field(description="Usual dosing / administration, simplified")
    key_warnings: list[str] = Field(description="Boxed warnings and important precautions")
    common_side_effects: list[str] = Field(description="From the label")
    most_reported_adverse_events: list[str] = Field(description="Top FAERS reactions with report counts")
    interactions: list[str] = []
    sources: list[str] = Field(description="openFDA endpoints used")
    disclaimer: str = DISCLAIMER


def build() -> Agent[None, DrugSummary]:
    cfg = get_llm_config(AGENT, default_tier="fast")
    return Agent(
        pai.model(cfg), output_type=DrugSummary, model_settings=pai.model_settings(cfg), retries=2, name=AGENT,
        instructions=("You explain medicines to non-experts using ONLY openFDA data. Always call get_drug_label and "
                      "top_adverse_reactions for the drug (use the generic name). Note that FAERS reports are "
                      "unverified and do not prove causation. Never give personal medical advice."),
        tools=safe_tools(get_drug_label, top_adverse_reactions),
    )


def run(prompt: str) -> DrugSummary:
    result = build().run_sync(prompt).output
    result.disclaimer = DISCLAIMER
    return result
