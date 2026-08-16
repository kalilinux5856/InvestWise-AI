from app.core.logging import app_logger

from app.models.transaction import (
    Transaction,
    TransactionType,
)

from app.repositories.transaction_repository import (
    TransactionRepository,
)

from app.repositories.investment_repository import (
    InvestmentRepository,
)
from app.repositories.portfolio_repository import PortfolioRepository

from app.services.portfolio_service import (
    PortfolioService,
)


class TransactionService:
    """
    Business logic for transactions.
    """

    @staticmethod
    async def _get_owned_investment(
        user_id: str,
        investment_id: str,
    ):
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
    async def create_transaction(
        user_id: str,
        investment_id: str,
        transaction_type: TransactionType,
        quantity: float,
        price_per_share: float,
        brokerage_fee: float = 0,
        notes: str | None = None,
    ) -> Transaction:

        investment = await TransactionService._get_owned_investment(
            user_id,
            investment_id,
        )

        transaction = Transaction(
            investment_id=investment_id,
            transaction_type=transaction_type,
            quantity=quantity,
            price_per_share=price_per_share,
            brokerage_fee=brokerage_fee,
            notes=notes,
        )

        if transaction_type == TransactionType.BUY:

            total_cost = (
                investment.quantity
                * investment.average_buy_price
            )

            new_cost = (
                quantity
                * price_per_share
            )

            new_quantity = (
                investment.quantity
                + quantity
            )

            investment.quantity = new_quantity

            investment.average_buy_price = (
                (total_cost + new_cost)
                / new_quantity
            )

        elif transaction_type == TransactionType.SELL:

            if quantity > investment.quantity:
                raise ValueError(
                    "Cannot sell more than owned quantity"
                )

            realized_profit = (
                price_per_share
                - investment.average_buy_price
            ) * quantity

            transaction.realized_profit = realized_profit

            investment.realized_profit += realized_profit

            investment.quantity -= quantity

        await TransactionRepository.create(
            transaction
        )

        await InvestmentRepository.update(
            investment
        )

        await PortfolioService.recalculate_portfolio(
            investment.portfolio_id
        )

        app_logger.info(
            f"Transaction created: {transaction.id}"
        )

        return transaction

    @staticmethod
    async def get_transactions(
        user_id: str,
        investment_id: str,
    ) -> list[Transaction]:
        await TransactionService._get_owned_investment(user_id, investment_id)
        return await TransactionRepository.get_by_investment(investment_id)
