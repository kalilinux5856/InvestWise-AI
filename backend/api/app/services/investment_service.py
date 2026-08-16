from app.core.logging import app_logger
from app.models.investment import Investment
from app.repositories.investment_repository import InvestmentRepository
from app.repositories.portfolio_repository import PortfolioRepository
from app.schemas.investment import (
    CreateInvestmentRequest,
    UpdateInvestmentRequest,
)
from app.services.portfolio_service import PortfolioService


class InvestmentService:
    """
    Business logic for investments.
    """

    @staticmethod
    async def get_owned_investment(
        user_id: str,
        investment_id: str,
    ) -> Investment:
        investment = await InvestmentRepository.get_by_id(investment_id)
        if investment is None:
            raise ValueError("Investment not found")

        portfolio = await PortfolioRepository.get_by_id(
            investment.portfolio_id,
        )
        if portfolio is None or portfolio.user_id != user_id:
            raise ValueError("Investment not found")
        return investment

    @staticmethod
    async def create_investment(
        user_id: str,
        data: CreateInvestmentRequest,
    ) -> Investment:

        portfolio = await PortfolioRepository.get_by_user(
            user_id
        )

        if portfolio is None:
            raise ValueError("Portfolio not found")

        symbol = data.symbol.upper().strip()

        # Check whether this stock already exists
        existing = await InvestmentRepository.get_by_symbol(
            str(portfolio.id),
            symbol,
        )

        if existing:

            # Existing position
            old_quantity = existing.quantity
            new_quantity = data.quantity

            old_invested = (
                old_quantity
                * existing.average_buy_price
            )

            new_invested = (
                new_quantity
                * data.average_buy_price
            )

            total_quantity = (
                old_quantity
                + new_quantity
            )

            # Weighted average purchase price
            if total_quantity > 0:
                existing.average_buy_price = (
                    old_invested + new_invested
                ) / total_quantity

            existing.quantity = total_quantity

            # Use the latest market price
            existing.current_price = (
                data.current_price
            )

            existing.company_name = (
                data.company_name
            )

            existing.sector = data.sector

            await InvestmentRepository.update(
                existing
            )

            investment = existing

            app_logger.info(
                f"Investment position increased: "
                f"{symbol} "
                f"quantity={total_quantity}"
            )

        else:

            # New stock position
            investment = Investment(
                portfolio_id=str(portfolio.id),
                symbol=symbol,
                company_name=data.company_name,
                quantity=data.quantity,
                average_buy_price=data.average_buy_price,
                current_price=data.current_price,
                sector=data.sector,
            )

            await InvestmentRepository.create(
                investment
            )

            app_logger.info(
                f"Investment added: {symbol}"
            )

        # Always recalculate portfolio totals
        await PortfolioService.recalculate_portfolio(
            str(portfolio.id)
        )

        return investment

    @staticmethod
    async def get_investments(
        user_id: str,
    ) -> list[Investment]:

        portfolio = await PortfolioRepository.get_by_user(
            user_id
        )

        if portfolio is None:
            return []

        investments = await InvestmentRepository.get_by_portfolio(
            str(portfolio.id)
        )

        # Repair duplicate legacy holdings for the same stock. New writes are
        # already merged in create_investment; this keeps older data consistent
        # and makes every symbol appear only once in the portfolio.
        holdings_by_symbol: dict[str, Investment] = {}
        for investment in investments:
            symbol = investment.symbol.upper().strip()
            existing = holdings_by_symbol.get(symbol)

            if existing is None:
                investment.symbol = symbol
                holdings_by_symbol[symbol] = investment
                continue

            total_quantity = existing.quantity + investment.quantity
            if total_quantity > 0:
                existing.average_buy_price = (
                    existing.quantity * existing.average_buy_price
                    + investment.quantity * investment.average_buy_price
                ) / total_quantity
            existing.quantity = total_quantity
            existing.current_price = investment.current_price
            existing.company_name = investment.company_name or existing.company_name
            existing.sector = investment.sector or existing.sector

            await InvestmentRepository.update(existing)
            await InvestmentRepository.delete(investment)

        if len(holdings_by_symbol) != len(investments):
            await PortfolioService.recalculate_portfolio(str(portfolio.id))

        return list(holdings_by_symbol.values())

    @staticmethod
    async def update_investment(
        user_id: str,
        investment_id: str,
        data: UpdateInvestmentRequest,
    ) -> Investment:
        investment = await InvestmentService.get_owned_investment(
            user_id,
            investment_id,
        )

        investment.quantity = data.quantity

        investment.average_buy_price = (
            data.average_buy_price
        )

        investment.current_price = (
            data.current_price
        )

        investment.sector = data.sector

        await InvestmentRepository.update(
            investment
        )

        await PortfolioService.recalculate_portfolio(
            investment.portfolio_id
        )

        app_logger.info(
            f"Investment updated: {investment.symbol}"
        )

        return investment

    @staticmethod
    async def delete_investment(
        user_id: str,
        investment_id: str,
    ) -> None:
        investment = await InvestmentService.get_owned_investment(
            user_id,
            investment_id,
        )

        portfolio_id = investment.portfolio_id

        await InvestmentRepository.delete(
            investment
        )

        await PortfolioService.recalculate_portfolio(
            portfolio_id
        )

        app_logger.info(
            f"Investment deleted: {investment.symbol}"
        )
