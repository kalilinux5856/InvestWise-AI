from app.models.investment import Investment

class InvestmentRepository:
    """
    Database operations for investments.
    """

    @staticmethod
    async def create(investment: Investment) -> Investment:
        await investment.insert()
        return investment

    @staticmethod
    async def get_by_portfolio(
        portfolio_id: str,
    ) -> list[Investment]:
        return await Investment.find(
            Investment.portfolio_id == portfolio_id
        ).to_list()

    @staticmethod
    async def get_by_symbol(
        portfolio_id: str,
        symbol: str,
    ) -> Investment | None:
        return await Investment.find_one(
            Investment.portfolio_id == portfolio_id,
            Investment.symbol == symbol.upper(),
        )

    @staticmethod
    async def get_by_id(
        investment_id: str,
    ) -> Investment | None:
        return await Investment.get(investment_id)

    @staticmethod
    async def update(
        investment: Investment,
    ) -> Investment:
        investment.updated_at = __import__("datetime").datetime.now(
            __import__("datetime").UTC
        )

        await investment.save()
        return investment

    @staticmethod
    async def delete(
        investment: Investment,
    ) -> None:
        await investment.delete()