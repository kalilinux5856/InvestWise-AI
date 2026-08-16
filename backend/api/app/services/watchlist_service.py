from app.core.logging import app_logger

from app.models.watchlist import Watchlist

from app.repositories.watchlist_repository import (
    WatchlistRepository,
)


class WatchlistService:
    """
    Business logic for watchlist.
    """

    @staticmethod
    async def add_to_watchlist(
        user_id: str,
        symbol: str,
        company_name: str,
        target_price=None,
        alert_enabled: bool = True,
    ) -> Watchlist:

        symbol = symbol.upper()

        existing = await WatchlistRepository.get_by_symbol(
            user_id,
            symbol,
        )

        if existing:
            raise ValueError(
                "Stock already exists in watchlist"
            )

        watchlist = Watchlist(
            user_id=user_id,
            symbol=symbol.upper(),
            company_name=company_name,
            target_price=target_price,
            alert_enabled=alert_enabled,
        )

        await WatchlistRepository.create(
            watchlist
        )

        app_logger.info(
            f"Added {symbol} to watchlist."
        )

        return watchlist

    @staticmethod
    async def get_watchlist(
        user_id: str,
    ) -> list[Watchlist]:

        return await WatchlistRepository.get_by_user(
            user_id
        )

    @staticmethod
    async def remove_from_watchlist(
        user_id: str,
        watchlist_id: str,
    ) -> None:

        watchlist = await WatchlistRepository.get_by_id(
            watchlist_id
        )

        if watchlist is None or watchlist.user_id != user_id:
            raise ValueError(
                "Watchlist item not found"
            )

        await WatchlistRepository.delete(
            watchlist
        )

        app_logger.info(
            f"Removed watchlist item {watchlist_id}"
        )
