from app.models.sip import SIP


class SIPRepository:
    """
    Database operations for SIPs.
    """

    @staticmethod
    async def create(
        sip: SIP,
    ) -> SIP:
        await sip.insert()
        return sip

    @staticmethod
    async def get_by_id(
        sip_id: str,
    ) -> SIP | None:
        return await SIP.get(sip_id)

    @staticmethod
    async def get_by_investment(
        investment_id: str,
    ) -> list[SIP]:
        return (
            await SIP.find(
                SIP.investment_id == investment_id
            ).to_list()
        )

    @staticmethod
    async def update(
        sip: SIP,
    ) -> SIP:
        await sip.save()
        return sip

    @staticmethod
    async def delete(
        sip: SIP,
    ) -> None:
        await sip.delete()