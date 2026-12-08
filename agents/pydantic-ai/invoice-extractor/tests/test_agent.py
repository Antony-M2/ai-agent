import pytest

from invoice_extractor.agent import EXAMPLE, Invoice, build, check_totals, read_document, run
from invoice_extractor.sample import ITEMS


def test_build(dummy_key):
    assert build() is not None


def test_sample_pdf_text():
    text = read_document("sample")
    assert "INV-2026-0042" in text and "Total due" in text


def test_check_totals_detects_errors():
    items = [{"description": d, "quantity": q, "unit_price": p, "amount": q * p} for d, q, p in ITEMS]
    subtotal = sum(i["amount"] for i in items)
    good = Invoice(invoice_number="1", invoice_date="2026-01-01", vendor_name="v", customer_name="c", currency="USD",
                   line_items=items, subtotal=subtotal, tax=1, total=subtotal + 1)
    assert check_totals(good) == []
    assert check_totals(good.model_copy(update={"total": 1.0}))


@pytest.mark.llm
def test_run_live():
    invoice = run(EXAMPLE)
    assert invoice.invoice_number == "INV-2026-0042"
    assert not check_totals(invoice)
