from datetime import datetime

from pydantic import BaseModel

from app.models.transaction import TransactionType


class CreateTransactionRequest(BaseModel):
    transaction_type: TransactionType
    quantity: float
    price_per_share: float
    brokerage_fee: float = 0
    notes: str | None = None


class TransactionResponse(BaseModel):
    id: str
    investment_id: str
    transaction_type: TransactionType
    quantity: float
    price_per_share: float
    brokerage_fee: float
    notes: str | None
    transaction_date: datetime
    created_at: datetime
    realized_profit: float = 0