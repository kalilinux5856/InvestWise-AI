from fastapi import APIRouter, HTTPException

from app.services.market_service import MarketService
from app.schemas.market import (
    QuoteResponse,
    HistoryResponse,
)

router = APIRouter(
    prefix="/market",
    tags=["Market"],
)


@router.get(
    "/quote/{symbol}",
    response_model=QuoteResponse,
)
async def get_quote(symbol: str):

    try:
        data = await MarketService.get_quote(symbol)

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    return QuoteResponse(**data)

@router.get(
    "/history/{symbol}",
    response_model=HistoryResponse,
)
async def get_history(
    symbol: str,
    period: str = "6mo",
):

    try:
        data = await MarketService.get_history(
            symbol,
            period,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    return HistoryResponse(**data)