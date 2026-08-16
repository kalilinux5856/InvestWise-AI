from pymongo import AsyncMongoClient
from beanie import init_beanie

from app.core.config import settings
from app.core.logging import app_logger
from app.models.user import User
from app.models.portfolio import Portfolio
from app.models.investment import Investment
from app.models.transaction import Transaction
from app.models.sip import SIP
from app.models.watchlist import Watchlist


document_models = [
    User,
    Portfolio,
    Investment,
    Transaction,
    SIP,
    Watchlist,
]


client: AsyncMongoClient | None = None


async def connect_to_mongodb() -> None:
    """
    Establish a connection to MongoDB and initialize Beanie.
    """
    global client

    app_logger.info("Connecting to MongoDB...")

    client = AsyncMongoClient(settings.mongodb_uri)

    await init_beanie(
    database=client[settings.database_name],
    document_models=[
        User,
        Portfolio,
        Investment,
        Transaction,
        SIP,
        Watchlist,
    ],
)

    app_logger.success("MongoDB connected successfully.")


async def close_mongodb_connection() -> None:
    """
    Close the MongoDB connection.
    """
    global client

    if client is not None:
        await client.aclose()
        client = None
        app_logger.info("MongoDB connection closed.")


async def mongodb_is_healthy() -> bool:
    """Return whether the configured MongoDB client can answer a ping."""
    if client is None:
        return False

    try:
        await client.admin.command("ping")
    except Exception:
        return False

    return True
