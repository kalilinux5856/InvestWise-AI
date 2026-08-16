from datetime import UTC, datetime
from enum import Enum

from beanie import Document
from pydantic import Field


class TransactionType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class Transaction(Document):
    """
    Individual buy/sell transaction.
    """

    investment_id: str

    transaction_type: TransactionType

    quantity: float

    price_per_share: float

    brokerage_fee: float = 0

    realized_profit: float = 0

    notes: str | None = None

    transaction_date: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name = "transactions"