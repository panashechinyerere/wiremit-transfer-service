from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")


def calculate_fee(amount: Decimal | float | int | str) -> Decimal:
    """Calculate 3% transfer fee with a USD 2.00 minimum, rounded to 2 decimal places."""
    dec_amount = Decimal(str(amount))
    raw_fee = dec_amount * FEE_RATE
    fee = max(raw_fee, MIN_FEE)
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)