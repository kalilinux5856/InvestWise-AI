from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.models.user import User
from app.models.sip import SIP

from app.schemas.sip import (
    CreateSIPRequest,
    SIPResponse,
)

from app.services.sip_service import SIPService


router = APIRouter(
    prefix="/sip",
    tags=["SIP"],
)


@router.post(
    "/{investment_id}",
    response_model=SIPResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_sip(
    investment_id: str,
    data: CreateSIPRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        sip = await SIPService.create_sip(
            user_id=str(current_user.id),
            investment_id=investment_id,
            amount=data.amount,
            frequency=data.frequency,
            next_execution_date=data.next_execution_date,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    return SIPResponse(
        id=str(sip.id),
        investment_id=sip.investment_id,
        amount=sip.amount,
        frequency=sip.frequency,
        next_execution_date=sip.next_execution_date,
        is_active=sip.is_active,
        created_at=sip.created_at,
    )


@router.get(
    "/{investment_id}",
    response_model=list[SIPResponse],
)
async def get_sips(
    investment_id: str,
    current_user: User = Depends(get_current_user),
):
    sips = await SIPService.get_sips(
        str(current_user.id),
        investment_id
    )

    return [
        SIPResponse(
            id=str(sip.id),
            investment_id=sip.investment_id,
            amount=sip.amount,
            frequency=sip.frequency,
            next_execution_date=sip.next_execution_date,
            is_active=sip.is_active,
            created_at=sip.created_at,
        )
        for sip in sips
    ]


@router.delete(
    "/{sip_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_sip(
    sip_id: str,
    current_user: User = Depends(get_current_user),
):
    try:
        await SIPService.delete_sip(
            str(current_user.id),
            sip_id
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )
