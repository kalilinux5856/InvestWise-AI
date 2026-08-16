from datetime import UTC, datetime
from decimal import Decimal

from beanie import Document
from pydantic import Field


class Watchlist(Document):
    """
    Watchlist item.
    """

    user_id: str

    symbol: str

    company_name: str

    target_price: float | None = None

    alert_enabled: bool = True

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name = "watchlist"