from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from .models import Order


class ValidationError(ValueError):
    """Raised when a record does not represent a valid order."""


def parse_order(record: dict[str, Any]) -> Order:
    """Validate and normalize one raw input record into an Order."""
    required = ("order_id", "customer_email", "order_date", "amount", "currency")
    missing = [name for name in required if record.get(name) in (None, "")]
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(missing)}")

    order_id = str(record["order_id"]).strip()
    email = str(record["customer_email"]).strip().lower()
    currency = str(record["currency"]).strip().upper()

    if not order_id:
        raise ValidationError("order_id must not be blank")
    if "@" not in email or email.startswith("@") or email.endswith("@"):
        raise ValidationError("customer_email is not a plausible email address")
    if len(currency) != 3 or not currency.isascii() or not currency.isalpha():
        raise ValidationError("currency must be a three-letter code")

    try:
        date_text = str(record["order_date"]).strip()
        order_date = date.fromisoformat(date_text)
        if order_date.isoformat() != date_text:
            raise ValueError("date must use the YYYY-MM-DD form")
    except ValueError as exc:
        raise ValidationError("order_date must use YYYY-MM-DD format") from exc

    try:
        amount = Decimal(str(record["amount"]).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError("amount must be a valid decimal number") from exc

    if not amount.is_finite():
        raise ValidationError("amount must be finite")
    if amount < 0:
        raise ValidationError("amount must not be negative")

    return Order(
        order_id=order_id,
        customer_email=email,
        order_date=order_date,
        amount=amount,
        currency=currency,
    )
