from app.core.logging import app_logger

from app.models.sip import SIP

from app.repositories.sip_repository import SIPRepository
from app.repositories.investment_repository import (
    InvestmentRepository,
)
from app.repositories.portfolio_repository import PortfolioRepository


class SIPService:
    """
    Business logic for SIPs.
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
    async def create_sip(
        user_id: str,
        investment_id: str,
        amount: float,
        frequency,
        next_execution_date,
    ) -> SIP:

        await SIPService._get_owned_investment(user_id, investment_id)

        sip = SIP(
            investment_id=investment_id,
            amount=amount,
            frequency=frequency,
            next_execution_date=next_execution_date,
        )

        await SIPRepository.create(sip)

        app_logger.info(
            f"SIP created: {sip.id}"
        )

        return sip
    @staticmethod
    async def get_sips(
        user_id: str,
        investment_id: str,
    ) -> list[SIP]:
        await SIPService._get_owned_investment(user_id, investment_id)
        return await SIPRepository.get_by_investment(
            investment_id
        )

    @staticmethod
    async def delete_sip(
        user_id: str,
        sip_id: str,
    ) -> None:

        sip = await SIPRepository.get_by_id(
            sip_id
        )

        if sip is None:
            raise ValueError(
                "SIP not found"
            )

        await SIPService._get_owned_investment(
            user_id,
            sip.investment_id,
        )

        await SIPRepository.delete(sip)
