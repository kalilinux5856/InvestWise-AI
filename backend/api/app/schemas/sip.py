from datetime import datetime

from pydantic import BaseModel

from app.models.sip import SIPFrequency


class CreateSIPRequest(BaseModel):
    amount: float
    frequency: SIPFrequency
    next_execution_date: datetime


class SIPResponse(BaseModel):
    id: str
    investment_id: str
    amount: float
    frequency: SIPFrequency
    next_execution_date: datetime
    is_active: bool
    created_at: datetime