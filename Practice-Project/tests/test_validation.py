from decimal import Decimal

import pytest

from order_pipeline.validation import ValidationError, parse_order


def test_parse_order_normalizes_fields():
    order = parse_order({
        "order_id": " A-100 ",
        "customer_email": " BUYER@EXAMPLE.COM ",
        "order_date": "2026-11-20",
        "amount": "125.50",
        "currency": "inr",
    })
    assert order.order_id == "A-100"
    assert order.customer_email == "buyer@example.com"
    assert order.amount == Decimal("125.50")
    assert order.currency == "INR"


@pytest.mark.parametrize("amount", ["-1", "NaN", "Infinity", "not-a-number"])
def test_invalid_amount_is_rejected(amount):
    record = {
        "order_id": "A-1", "customer_email": "a@example.com",
        "order_date": "2026-11-20", "amount": amount, "currency": "USD",
    }
    with pytest.raises(ValidationError):
        parse_order(record)


def test_date_requires_iso_yyyy_mm_dd_form():
    record = {
        "order_id": "A-1", "customer_email": "a@example.com",
        "order_date": "20261120", "amount": "10", "currency": "USD",
    }
    with pytest.raises(ValidationError, match="YYYY-MM-DD"):
        parse_order(record)


def test_currency_code_must_be_ascii_letters():
    record = {
        "order_id": "A-1", "customer_email": "a@example.com",
        "order_date": "2026-11-20", "amount": "10", "currency": "INÇ",
    }
    with pytest.raises(ValidationError, match="three-letter code"):
        parse_order(record)
