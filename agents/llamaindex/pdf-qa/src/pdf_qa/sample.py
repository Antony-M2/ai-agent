"""Generates a multi-page sample policy handbook PDF (fictional company) for the PDF Q&A agent."""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF

PAGES = {
    "1. Introduction": (
        "This handbook describes customer-facing policies of Larkspur Outdoor Gear (a fictional retailer). "
        "It applies to online and in-store purchases made on or after 1 January 2026. The Customer Experience "
        "team owns this document and reviews it every six months."),
    "2. Returns and Refunds": (
        "Customers may return unused items within 45 days of delivery for a full refund to the original payment "
        "method. Items marked 'final sale' cannot be returned. Refunds are issued within 5 business days after the "
        "warehouse inspects the item. Return shipping is free for members of the Trailhead loyalty programme; "
        "other customers pay a flat 6.95 USD return label fee. Exceptions to the 45-day window (for example a "
        "return on day 60) must be approved by a Customer Experience team lead; refunds above 1,000 USD also "
        "require sign-off from the Finance manager."),
    "3. Warranty": (
        "Tents, backpacks and sleeping bags carry a 2-year limited warranty against manufacturing defects. "
        "Footwear carries a 1-year warranty. Damage from misuse, normal wear or unauthorised repairs is not "
        "covered. Warranty claims require proof of purchase and photos of the defect; approved claims are "
        "repaired, replaced or refunded at Larkspur's discretion."),
    "4. Shipping": (
        "Standard shipping (3-6 business days) is free on orders over 75 USD. Express shipping (1-2 business "
        "days) costs 19.00 USD. Orders placed before 2 pm Pacific time on a business day ship the same day. "
        "International shipping is available to Canada, the UK and the EU; customs duties are paid by the "
        "customer."),
    "5. Price Match and Privacy": (
        "Larkspur matches the price of identical in-stock items from authorised retailers within 14 days of "
        "purchase; marketplace sellers and clearance prices are excluded. Customer data is retained for 7 years "
        "for tax purposes and is never sold. Customers can request deletion of marketing data by emailing "
        "privacy@larkspur.example."),
}


def build_sample(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf = FPDF()
    for heading, body in PAGES.items():
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Larkspur Outdoor Gear - Customer Policy Handbook", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 10, heading, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, body)
    pdf.output(str(path))
    return path
