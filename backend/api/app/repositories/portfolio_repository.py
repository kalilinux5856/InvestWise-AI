from app.models.portfolio import Portfolio


class PortfolioRepository:
    """
    Database operations for Portfolio.
    """

    @staticmethod
    async def create(portfolio: Portfolio) -> Portfolio:
        await portfolio.insert()
        return portfolio

    @staticmethod
    async def get_by_user(user_id: str) -> Portfolio | None:
        return await Portfolio.find_one(
            Portfolio.user_id == user_id
        )

    @staticmethod
    async def update(portfolio: Portfolio) -> Portfolio:
        await portfolio.save()
        return portfolio

    @staticmethod
    async def delete(portfolio: Portfolio) -> None:
        await portfolio.delete()

    @staticmethod
    async def get_by_id(
        portfolio_id: str,
    ) -> Portfolio | None:
        return await Portfolio.get(portfolio_id)