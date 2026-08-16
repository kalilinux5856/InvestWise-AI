from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.investment import (
    CreateInvestmentRequest,
    UpdateInvestmentRequest,
    InvestmentResponse,
)
from app.services.investment_service import InvestmentService

router = APIRouter(
    prefix="/investments",
    tags=["Investments"],
)


@router.post(
    "",
    response_model=InvestmentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_investment(
    data: CreateInvestmentRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        investment = await InvestmentService.create_investment(
            str(current_user.id),
            data,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

    return InvestmentResponse(
        id=str(investment.id),
        portfolio_id=investment.portfolio_id,
        symbol=investment.symbol,
        company_name=investment.company_name,
        quantity=investment.quantity,
        average_buy_price=investment.average_buy_price,
        current_price=investment.current_price,
        sector=investment.sector,
        created_at=investment.created_at,
    )


@router.get(
    "",
    response_model=list[InvestmentResponse],
)
async def get_investments(
    current_user: User = Depends(get_current_user),
):
    investments = await InvestmentService.get_investments(
        str(current_user.id)
    )

    return [
        InvestmentResponse(
            id=str(item.id),
            portfolio_id=item.portfolio_id,
            symbol=item.symbol,
            company_name=item.company_name,
            quantity=item.quantity,
            average_buy_price=item.average_buy_price,
            current_price=item.current_price,
            sector=item.sector,
            created_at=item.created_at,
        )
        for item in investments
    ]

@router.put(
    "/{investment_id}",
    response_model=InvestmentResponse,
)
async def update_investment(
    investment_id: str,
    data: UpdateInvestmentRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        investment = await InvestmentService.update_investment(
            str(current_user.id),
            investment_id,
            data,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )

    return InvestmentResponse(
        id=str(investment.id),
        portfolio_id=investment.portfolio_id,
        symbol=investment.symbol,
        company_name=investment.company_name,
        quantity=investment.quantity,
        average_buy_price=investment.average_buy_price,
        current_price=investment.current_price,
        sector=investment.sector,
        created_at=investment.created_at,
    )

@router.delete(
    "/{investment_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_investment(
    investment_id: str,
    current_user: User = Depends(get_current_user),
):
    try:
        await InvestmentService.delete_investment(
            str(current_user.id),
            investment_id
        )
    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )
