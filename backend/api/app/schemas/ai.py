from pydantic import BaseModel


class ModelDetail(BaseModel):
    lstm_probability: float


class SentimentDetail(BaseModel):
    label: str
    score: float
    article_count: int
    probability: float


class TechnicalDetail(BaseModel):
    rsi: float | None = None
    sma50: float | None = None
    macd: float | None = None
    signal: float | None = None
    volume_ratio: float | None = None


class AIAnalysisResponse(BaseModel):
    symbol: str
    recommendation: str
    confidence: float
    summary: str
    price: float
    currency: str
    strengths: list[str]
    risks: list[str]
    prediction: str
    final_probability: float
    model: ModelDetail
    sentiment: SentimentDetail
    technical: TechnicalDetail