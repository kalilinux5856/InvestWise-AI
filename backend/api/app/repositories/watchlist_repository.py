from app.models.watchlist import Watchlist


class WatchlistRepository:
    """
    Database operations for watchlist.
    """

    @staticmethod
    async def create(
        watchlist: Watchlist,
    ) -> Watchlist:
        await watchlist.insert()
        return watchlist

    @staticmethod
    async def get_by_user(
        user_id: str,
    ) -> list[Watchlist]:
        return (
            await Watchlist.find(
                Watchlist.user_id == user_id
            ).to_list()
        )

    @staticmethod
    async def get_by_id(
        watchlist_id: str,
    ) -> Watchlist | None:
        return await Watchlist.get(
            watchlist_id
        )

    @staticmethod
    async def get_by_symbol(
        user_id: str,
        symbol: str,
    ) -> Watchlist | None:
        return await Watchlist.find_one(
            Watchlist.user_id == user_id,
            Watchlist.symbol == symbol,
        )

    @staticmethod
    async def delete(
        watchlist: Watchlist,
    ) -> None:
        await watchlist.delete()