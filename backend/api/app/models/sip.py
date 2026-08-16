from datetime import UTC, datetime
from enum import Enum

from beanie import Document
from pydantic import Field


class SIPFrequency(str, Enum):
    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"


class SIP(Document):
    investment_id: str

    amount: float

    frequency: SIPFrequency = SIPFrequency.MONTHLY

    next_execution_date: datetime

    is_active: bool = True

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    class Settings:
        name = "sips"