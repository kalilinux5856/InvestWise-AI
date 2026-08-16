from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.portfolio import PortfolioResponse
from app.services.portfolio_service import PortfolioService

router = APIRouter(
    prefix="/portfolio",
    tags=["Portfolio"],
)


@router.post(
    "",
    response_model=PortfolioResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_portfolio(
    current_user: User = Depends(get_current_user),
):
    portfolio = await PortfolioService.create_portfolio(
        str(current_user.id)
    )

    return PortfolioResponse(
        id=str(portfolio.id),
        portfolio_name=portfolio.portfolio_name,
        total_invested=portfolio.total_invested,
        current_value=portfolio.current_value,
        total_profit_loss=portfolio.total_profit_loss,
        created_at=portfolio.created_at,
    )


@router.get(
    "",
    response_model=PortfolioResponse,
)
async def get_portfolio(
    current_user: User = Depends(get_current_user),
):
    portfolio = await PortfolioService.get_portfolio(
        str(current_user.id)
    )

    if portfolio is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Portfolio not found",
        )

    return PortfolioResponse(
        id=str(portfolio.id),
        portfolio_name=portfolio.portfolio_name,
        total_invested=portfolio.total_invested,
        current_value=portfolio.current_value,
        total_profit_loss=portfolio.total_profit_loss,
        created_at=portfolio.created_at,
    )