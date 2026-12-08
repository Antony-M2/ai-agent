"""Generates a realistic sample invoice PDF (fictional companies) so the agent can run out of the box."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

ITEMS = [  # description, qty, unit price
    ("Data pipeline setup (Airflow, 3 DAGs)", 1, 2400.00),
    ("LLM agent development - hours", 32, 85.00),
    ("Vector database hosting - monthly", 2, 149.50),
    ("Support retainer", 1, 600.00),
]
TAX_RATE = 0.18


def build_sample(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, "Bluefin Data Services Pvt Ltd", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    for line in ("42 Lake View Road, Chennai 600042, India", "GSTIN 33ABCDE1234F1Z5", ""):
        pdf.cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 8, "TAX INVOICE", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=10)
    for line in ("Invoice number: INV-2026-0042", "Invoice date: 2026-11-28", "Due date: 2026-12-28",
                 "Bill to: Harbor & Pine Retail LLC, 900 Market St, San Francisco, CA 94102, USA",
                 "Currency: USD", ""):
        pdf.cell(0, 5, line, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 10)
    for text, width in (("Description", 100), ("Qty", 20), ("Unit price", 35), ("Amount", 35)):
        pdf.cell(width, 7, text, border=1)
    pdf.ln()
    pdf.set_font("Helvetica", size=10)
    subtotal = 0.0
    for desc, qty, price in ITEMS:
        amount = qty * price
        subtotal += amount
        for text, width in ((desc, 100), (str(qty), 20), (f"{price:,.2f}", 35), (f"{amount:,.2f}", 35)):
            pdf.cell(width, 7, text, border=1)
        pdf.ln()
    tax = round(subtotal * TAX_RATE, 2)
    for label, value in (("Subtotal", subtotal), ("IGST 18%", tax), ("Total due", subtotal + tax)):
        pdf.cell(155, 7, label, align="R")
        pdf.cell(35, 7, f"{value:,.2f}", border=1)
        pdf.ln()
    pdf.ln(4)
    pdf.cell(0, 5, "Payment: wire to HDFC Bank, A/C 50200012345678, IFSC HDFC0001234. Terms: Net 30.")
    pdf.output(str(path))
    return path
