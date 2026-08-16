from pydantic import BaseModel


class PortfolioAnalyticsResponse(BaseModel):
    portfolio_id: str

    invested_amount: float

    current_value: float

    unrealized_profit: float

    realized_profit: float

    total_return: float

    return_percentage: float

    number_of_holdings: int