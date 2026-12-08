"""Invoice Data Extractor - PDF/text -> typed Invoice, with an output validator that checks the arithmetic.

If line items do not add up, the validator raises ``ModelRetry`` and the model must re-read the document.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

from pydantic import BaseModel, Field
from pydantic_ai import Agent, ModelRetry
from pypdf import PdfReader

from agentkit import get_llm_config
from agentkit.adapters import pydantic_ai as pai
from invoice_extractor.sample import build_sample

AGENT = "invoice-extractor"
EXAMPLE = "sample"
SAMPLE = Path(__file__).resolve().parents[2] / ".data" / "sample-invoice.pdf"
TOLERANCE = 0.02


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    amount: float


class Invoice(BaseModel):
    invoice_number: str
    invoice_date: date
    due_date: date | None = None
    vendor_name: str
    vendor_tax_id: str | None = None
    customer_name: str
    currency: str = Field(description="ISO 4217 code")
    line_items: list[LineItem]
    subtotal: float
    tax: float
    total: float
    payment_terms: str | None = None


def read_document(source: str) -> str:
    """Return the invoice text from 'sample', a .pdf / .txt path, or raw invoice text."""
    if source.strip().lower() == "sample":
        source = str(SAMPLE if SAMPLE.exists() else build_sample(SAMPLE))
    path = Path(source).expanduser()
    if path.suffix.lower() == ".pdf" and path.is_file():
        return "\n".join(page.extract_text() or "" for page in PdfReader(path).pages)
    if path.suffix.lower() in {".txt", ".md"} and path.is_file():
        return path.read_text(encoding="utf-8")
    return source


def check_totals(invoice: Invoice) -> list[str]:
    problems = []
    for item in invoice.line_items:
        if abs(item.quantity * item.unit_price - item.amount) > TOLERANCE:
            problems.append(f"'{item.description}': {item.quantity} x {item.unit_price} != {item.amount}")
    if abs(sum(i.amount for i in invoice.line_items) - invoice.subtotal) > TOLERANCE:
        problems.append(f"line items sum to {sum(i.amount for i in invoice.line_items):.2f}, "
                        f"not subtotal {invoice.subtotal:.2f}")
    if abs(invoice.subtotal + invoice.tax - invoice.total) > TOLERANCE:
        problems.append(f"subtotal + tax = {invoice.subtotal + invoice.tax:.2f}, not total {invoice.total:.2f}")
    return problems


def build() -> Agent[None, Invoice]:
    cfg = get_llm_config(AGENT, default_tier="lite")
    agent = Agent(
        pai.model(cfg), output_type=Invoice, model_settings=pai.model_settings(cfg), retries=3, name=AGENT,
        instructions=("Extract the invoice exactly as printed. Numbers as plain floats (no thousands separators), "
                      "dates as ISO dates. Do not compute values that are not on the document."),
    )

    @agent.output_validator
    def validate(invoice: Invoice) -> Invoice:
        if problems := check_totals(invoice):
            raise ModelRetry("The extracted numbers are inconsistent: " + "; ".join(problems) + ". Re-read them.")
        return invoice

    return agent


def run(prompt: str) -> Invoice:
    return build().run_sync("Invoice document:\n\n" + read_document(prompt)).output
