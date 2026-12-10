from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

TransferStatus = Literal["PENDING", "PAID", "FAILED", "CANCELLED"]


class TransferCreate(BaseModel):
    model_config = ConfigDict(
        populate_by_name=True,
        json_schema_extra={
            "example": {
                "customerId": 1,
                "recipientId": 1,
                "amount": 100.00,
            }
        },
    )

    customer_id: int = Field(..., alias="customerId", gt=0, description="ID of the sending customer")
    recipient_id: int = Field(..., alias="recipientId", gt=0, description="ID of a recipient belonging to the customer")
    amount: Decimal = Field(..., description="Transfer amount in USD (10.00 to 1000.00)")

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, value: Decimal) -> Decimal:
        if value < Decimal("10.00") or value > Decimal("1000.00"):
            raise ValueError("Amount must be between 10.00 and 1000.00 USD.")
        if value.as_tuple().exponent < -2:
            raise ValueError("Amount cannot have more than 2 decimal places.")
        return value.quantize(Decimal("0.01"))


class TransferResponse(BaseModel):
    id: int
    customerId: int
    recipientId: int
    amount: float
    fee: float
    total: float
    status: TransferStatus
    createdAt: datetime
