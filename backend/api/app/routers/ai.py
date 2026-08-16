from fastapi import APIRouter, HTTPException

from app.schemas.ai import AIAnalysisResponse
from app.services.ai_service import AIService

router = APIRouter(
    prefix="/ai",
    tags=["AI"],
)


@router.get(
    "/analyze/{symbol}",
    response_model=AIAnalysisResponse,
)
async def analyze(symbol: str):

    try:
        data = await AIService.analyze(symbol)
    except (KeyError, ValueError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return AIAnalysisResponse(**data)
