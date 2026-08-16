from app.core.logging import app_logger

from app.models.portfolio import Portfolio

from app.repositories.portfolio_repository import (
    PortfolioRepository,
)


class PortfolioService:
    """
    Business logic for portfolio operations.
    """

    @staticmethod
    async def create_portfolio(
        user_id: str,
    ) -> Portfolio:

        existing = await PortfolioRepository.get_by_user(
            user_id
        )

        if existing:
            return existing

        portfolio = Portfolio(
            user_id=user_id,
        )

        await PortfolioRepository.create(
            portfolio
        )

        app_logger.info(
            f"Portfolio created for user {user_id}"
        )

        return portfolio

    @staticmethod
    async def get_portfolio(
        user_id: str,
    ) -> Portfolio | None:

        return await PortfolioRepository.get_by_user(
            user_id
        )

    @staticmethod
    async def recalculate_portfolio(
        portfolio_id: str,
    ) -> Portfolio:

        from app.repositories.investment_repository import (
            InvestmentRepository,
        )

        portfolio = await PortfolioRepository.get_by_id(
            portfolio_id
        )

        if portfolio is None:
            raise ValueError("Portfolio not found")

        investments = (
            await InvestmentRepository.get_by_portfolio(
                portfolio_id
            )
        )

        total_invested = 0.0
        current_value = 0.0

        for investment in investments:
            total_invested += (
                investment.quantity
                * investment.average_buy_price
            )

            current_value += (
                investment.quantity
                * investment.current_price
            )

        portfolio.total_invested = total_invested
        portfolio.current_value = current_value
        portfolio.total_profit_loss = (
            current_value - total_invested
        )

        await PortfolioRepository.update(
            portfolio
        )

        return portfolio
