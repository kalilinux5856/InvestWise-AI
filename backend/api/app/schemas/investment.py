from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CreateInvestmentRequest(BaseModel):
    symbol: str
    company_name: str
    quantity: float
    average_buy_price: float
    current_price: float
    sector: str | None = None

class UpdateInvestmentRequest(BaseModel):
    quantity: float
    average_buy_price: float
    current_price: float
    sector: str | None = None

class InvestmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str

    portfolio_id: str

    symbol: str
    company_name: str

    quantity: float
    average_buy_price: float
    current_price: float

    sector: str | None

    created_at: datetime