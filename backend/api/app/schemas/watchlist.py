from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel


class CreateWatchlistRequest(BaseModel):
    symbol: str
    company_name: str
    target_price: float | None = None
    alert_enabled: bool = True


class WatchlistResponse(BaseModel):
    id: str
    user_id: str
    symbol: str
    company_name: str
    target_price: Decimal | None
    alert_enabled: bool
    created_at: datetime