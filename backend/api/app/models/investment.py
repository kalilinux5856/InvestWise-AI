from datetime import UTC, datetime

from beanie import Document
from pydantic import Field


class Investment(Document):
    """
    Stores an individual investment.
    """

    portfolio_id: str

    symbol: str
    company_name: str

    quantity: float
    average_buy_price: float
    current_price: float

    realized_profit: float = 0.0

    sector: str | None = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name = "investments"