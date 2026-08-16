from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PortfolioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str

    portfolio_name: str

    total_invested: float

    current_value: float

    total_profit_loss: float

    created_at: datetime