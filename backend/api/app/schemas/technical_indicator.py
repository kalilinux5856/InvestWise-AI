from pydantic import BaseModel


class SMAResponse(BaseModel):
    symbol: str
    sma: float

class EMAResponse(BaseModel):
    symbol: str
    ema: float

class RSIResponse(BaseModel):
    symbol: str
    rsi: float

class MACDResponse(BaseModel):
    symbol: str
    macd: float
    signal: float
    histogram: float

class BollingerResponse(BaseModel):
    symbol: str
    upper: float
    middle: float
    lower: float

class VolumeResponse(BaseModel):
    symbol: str
    current_volume: int
    average_volume: float
    volume_ratio: float

class FiftyTwoWeekResponse(BaseModel):
    symbol: str
    current_price: float
    high_52w: float
    low_52w: float
    distance_from_high: float
    distance_from_low: float

class ReturnResponse(BaseModel):
    symbol: str
    daily_return: float
    weekly_return: float
    monthly_return: float
    yearly_return: float

class VolatilityResponse(BaseModel):
    symbol: str
    daily_volatility: float
    annual_volatility: float

class AnalysisResponse(BaseModel):
    symbol: str
    company_name: str

    current_price: float
    previous_close: float
    change: float
    change_percent: float
    currency: str | None

    sma: float
    ema: float
    rsi: float

    macd: float
    signal: float
    histogram: float

    upper: float
    middle: float
    lower: float

    current_volume: int
    average_volume: float
    volume_ratio: float

    high_52w: float
    low_52w: float
    distance_from_high: float
    distance_from_low: float

    daily_return: float
    weekly_return: float
    monthly_return: float
    yearly_return: float

    daily_volatility: float
    annual_volatility: float

    recommendation: str