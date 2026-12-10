from decimal import Decimal
import pytest
from app.fees import calculate_fee


@pytest.mark.parametrize(
    "amount,expected_fee",
    [
        ("10.00", Decimal("2.00")),
        ("50.00", Decimal("2.00")),
        ("66.67", Decimal("2.00")),
        ("100.00", Decimal("3.00")),
        ("1000.00", Decimal("30.00")),
    ],
)
def test_calculate_fee(amount: str, expected_fee: Decimal) -> None:
    assert calculate_fee(amount) == expected_fee