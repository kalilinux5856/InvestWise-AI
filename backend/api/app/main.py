from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.core.config import settings
from app.core.database import (
    close_mongodb_connection,
    connect_to_mongodb,
)
from app.core.logging import app_logger
from app.middleware.rate_limit import RateLimitMiddleware

from app.routers.auth import router as auth_router
from app.routers.health import router as health_router
from app.routers.portfolio import router as portfolio_router
from app.routers.investment import router as investment_router
from app.routers.transaction import router as transaction_router
from app.routers.analytics import (router as analytics_router,)
from app.routers.sip import router as sip_router
from app.routers.watchlist import (router as watchlist_router,)
from app.routers.market import router as market_router
from app.routers.technical_indicator import (router as technical_indicator_router,)
from app.routers.ai import router as ai_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    app_logger.info("Starting InvestWise AI Backend...")

    await connect_to_mongodb()

    yield

    await close_mongodb_connection()

    app_logger.info("Backend shutdown complete.")


app = FastAPI(
    title=settings.project_name,
    version=settings.version,
    lifespan=lifespan,
)

allowed_origins = [
    origin.strip()
    for origin in settings.allowed_origins.split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.jwt_secret_key,
    same_site="lax",
    https_only=settings.environment.lower() == "production",
)
app.add_middleware(RateLimitMiddleware)

app.include_router(auth_router)
app.include_router(portfolio_router)
app.include_router(investment_router)
app.include_router(transaction_router)
app.include_router(sip_router)
app.include_router(health_router)
app.include_router(watchlist_router)
app.include_router(market_router)
app.include_router(analytics_router)
app.include_router(technical_indicator_router)
app.include_router(ai_router)

@app.get("/")
async def root():
    return {
        "status": "running",
        "project": settings.project_name,
        "version": settings.version,
    }
