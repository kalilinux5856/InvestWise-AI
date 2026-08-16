from datetime import UTC, datetime

from beanie import Document
from pydantic import Field


class Portfolio(Document):
    """
    Represents a user's investment portfolio.
    """

    user_id: str

    portfolio_name: str = "My Portfolio"

    total_invested: float = 0.0

    current_value: float = 0.0

    total_profit_loss: float = 0.0

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name = "portfolios"