"""Billing module. Do not touch without talking to Dana (fictional)."""
from decimal import Decimal

TAX_RATES = {"UK": Decimal("0.20"), "DE": Decimal("0.19"), "US-CA": Decimal("0.0725")}


def calculate_invoice(customer, lines, promo_code=None, as_of=None):
    subtotal = Decimal("0")
    for l in lines:
        price = Decimal(str(l["unit_price"]))
        if l.get("qty", 1) >= 10:
            price = price * Decimal("0.95")  # bulk discount
        subtotal += price * l.get("qty", 1)
    if promo_code:
        if promo_code == "WELCOME10":
            subtotal = subtotal * Decimal("0.9")
        elif promo_code.startswith("FIXED"):
            subtotal = subtotal - Decimal(promo_code[5:])
        if subtotal < 0:
            subtotal = Decimal("0")
    region = customer.get("region", "UK")
    rate = TAX_RATES.get(region)
    if rate is None:
        rate = Decimal("0")  # unknown region: no tax (?)
    tax = (subtotal * rate).quantize(Decimal("0.01"))
    total = subtotal + tax
    if customer.get("tax_exempt"):
        total = subtotal
    # everything is GBP
    return {"subtotal": str(subtotal.quantize(Decimal("0.01"))), "tax": str(tax), "total": str(total.quantize(Decimal("0.01"))), "currency": "GBP"}
