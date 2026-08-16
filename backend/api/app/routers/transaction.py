from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.models.user import User

from app.schemas.transaction import (
    CreateTransactionRequest,
    TransactionResponse,
)

from app.services.transaction_service import (
    TransactionService,
)

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"],
)


@router.post(
    "/{investment_id}",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_transaction(
    investment_id: str,
    data: CreateTransactionRequest,
    current_user: User = Depends(get_current_user),
):

    try:
        transaction = await TransactionService.create_transaction(
            str(current_user.id),
            investment_id,
            data.transaction_type,
            data.quantity,
            data.price_per_share,
            data.brokerage_fee,
            data.notes,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    return TransactionResponse(
        id=str(transaction.id),
        investment_id=transaction.investment_id,
        transaction_type=transaction.transaction_type,
        quantity=transaction.quantity,
        price_per_share=transaction.price_per_share,
        brokerage_fee=transaction.brokerage_fee,
        notes=transaction.notes,
        transaction_date=transaction.transaction_date,
        created_at=transaction.created_at,
        realized_profit=transaction.realized_profit,
    )


@router.get(
    "/{investment_id}",
    response_model=list[TransactionResponse],
)
async def get_transactions(
    investment_id: str,
    current_user: User = Depends(get_current_user),
):

    transactions = await TransactionService.get_transactions(
        str(current_user.id),
        investment_id
    )

    return [
        TransactionResponse(
            id=str(transaction.id),
            investment_id=transaction.investment_id,
            transaction_type=transaction.transaction_type,
            quantity=transaction.quantity,
            price_per_share=transaction.price_per_share,
            brokerage_fee=transaction.brokerage_fee,
            notes=transaction.notes,
            transaction_date=transaction.transaction_date,
            created_at=transaction.created_at,
            realized_profit=transaction.realized_profit,
        )
        for transaction in transactions
    ]
