from fastapi import APIRouter

from app.services.technical_indicator_service import (
    TechnicalIndicatorService,
)

from app.schemas.technical_indicator import (
    SMAResponse,
    EMAResponse,
    RSIResponse,
    MACDResponse,
    BollingerResponse,
    VolumeResponse,
    FiftyTwoWeekResponse,
    ReturnResponse,
    VolatilityResponse,
    AnalysisResponse,
)

router = APIRouter(
    prefix="/technical",
    tags=["Technical Indicators"],
)


@router.get(
    "/sma/{symbol}",
    response_model=SMAResponse,
)
async def get_sma(
    symbol: str,
):

    data = await TechnicalIndicatorService.sma(
        symbol
    )

    return SMAResponse(**data)

@router.get(
    "/ema/{symbol}",
    response_model=EMAResponse,
)
async def get_ema(symbol: str):

    data = await TechnicalIndicatorService.ema(symbol)

    return EMAResponse(**data)

@router.get(
    "/rsi/{symbol}",
    response_model=RSIResponse,
)
async def get_rsi(symbol: str):

    data = await TechnicalIndicatorService.rsi(symbol)

    return RSIResponse(**data)

@router.get(
    "/bollinger/{symbol}",
    response_model=BollingerResponse,
)
async def get_bollinger(symbol: str):

    data = await TechnicalIndicatorService.bollinger(
        symbol
    )

    return BollingerResponse(**data)

@router.get(
    "/macd/{symbol}",
    response_model=MACDResponse,
)
async def get_macd(symbol: str):

    data = await TechnicalIndicatorService.macd(
        symbol
    )

    return MACDResponse(**data)

@router.get(
    "/volume/{symbol}",
    response_model=VolumeResponse,
)
async def get_volume(symbol: str):

    data = await TechnicalIndicatorService.volume_analysis(
        symbol
    )

    return VolumeResponse(**data)

@router.get(
    "/52week/{symbol}",
    response_model=FiftyTwoWeekResponse,
)
async def get_fifty_two_week(symbol: str):

    data = await TechnicalIndicatorService.fifty_two_week(
        symbol
    )

    return FiftyTwoWeekResponse(**data)

@router.get(
    "/returns/{symbol}",
    response_model=ReturnResponse,
)
async def get_returns(symbol: str):

    data = await TechnicalIndicatorService.returns(
        symbol
    )

    return ReturnResponse(**data)

@router.get(
    "/volatility/{symbol}",
    response_model=VolatilityResponse,
)
async def get_volatility(symbol: str):

    data = await TechnicalIndicatorService.volatility(
        symbol
    )

    return VolatilityResponse(**data)

@router.get(
    "/analyze/{symbol}",
    response_model=AnalysisResponse,
)
async def analyze(symbol: str):

    data = await TechnicalIndicatorService.analyze(
        symbol
    )

    return AnalysisResponse(**data)