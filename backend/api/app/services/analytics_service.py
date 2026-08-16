from app.repositories.investment_repository import (
    InvestmentRepository,
)
from app.repositories.portfolio_repository import PortfolioRepository

from app.services.market_service import (
    MarketService,
)


class AnalyticsService:

    @staticmethod
    async def portfolio_summary(
        user_id: str,
        portfolio_id: str,
    ):

        portfolio = await PortfolioRepository.get_by_id(portfolio_id)
        if portfolio is None or portfolio.user_id != user_id:
            raise ValueError("Portfolio not found")

        investments = (
            await InvestmentRepository.get_by_portfolio(
                portfolio_id
            )
        )

        invested_amount = 0.0
        current_value = 0.0
        realized_profit = 0.0

        for investment in investments:

            quote = await MarketService.get_quote(
                investment.symbol
            )

            current_price = quote["current_price"]

            invested_amount += (
                investment.quantity
                * investment.average_buy_price
            )

            current_value += (
                investment.quantity
                * current_price
            )

            realized_profit += (
                investment.realized_profit
            )

        unrealized_profit = (
            current_value
            - invested_amount
        )

        total_return = (
            unrealized_profit
            + realized_profit
        )

        percentage = 0

        if invested_amount > 0:

            percentage = (
                total_return
                / invested_amount
            ) * 100

        return {
            "portfolio_id": portfolio_id,
            "invested_amount": invested_amount,
            "current_value": current_value,
            "unrealized_profit": unrealized_profit,
            "realized_profit": realized_profit,
            "total_return": total_return,
            "return_percentage": percentage,
            "number_of_holdings": len(
                investments
            ),
        }
