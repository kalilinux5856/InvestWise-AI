from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import (
    get_current_user,
)

from app.models.user import User

from app.schemas.analytics import (
    PortfolioAnalyticsResponse,
)

from app.services.analytics_service import (
    AnalyticsService,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get(
    "/{portfolio_id}",
    response_model=PortfolioAnalyticsResponse,
)
async def portfolio_summary(
    portfolio_id: str,
    current_user: User = Depends(
        get_current_user
    ),
):

    try:
        data = await AnalyticsService.portfolio_summary(
            str(current_user.id),
            portfolio_id,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        ) from error

    return PortfolioAnalyticsResponse(
        **data
    )
