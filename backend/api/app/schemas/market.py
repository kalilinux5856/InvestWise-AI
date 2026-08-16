from pydantic import BaseModel
from datetime import datetime

class PricePoint(BaseModel):
    date: datetime
    close: float

class HistoryResponse(BaseModel):
    symbol: str
    history: list[PricePoint]

class QuoteResponse(BaseModel):
    symbol: str
    company_name: str
    current_price: float
    previous_close: float
    change: float
    change_percent: float
    currency: str