from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.models.user import User

from app.schemas.watchlist import (
    CreateWatchlistRequest,
    WatchlistResponse,
)

from app.services.watchlist_service import (
    WatchlistService,
)


router = APIRouter(
    prefix="/watchlist",
    tags=["Watchlist"],
)


@router.post(
    "",
    response_model=WatchlistResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_to_watchlist(
    data: CreateWatchlistRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        watchlist = await WatchlistService.add_to_watchlist(
            user_id=str(current_user.id),
            symbol=data.symbol,
            company_name=data.company_name,
            target_price=data.target_price,
            alert_enabled=data.alert_enabled,
        )

    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    return WatchlistResponse(
        id=str(watchlist.id),
        user_id=watchlist.user_id,
        symbol=watchlist.symbol,
        company_name=watchlist.company_name,
        target_price=watchlist.target_price,
        alert_enabled=watchlist.alert_enabled,
        created_at=watchlist.created_at,
    )


@router.get(
    "",
    response_model=list[WatchlistResponse],
)
async def get_watchlist(
    current_user: User = Depends(get_current_user),
):
    watchlist = await WatchlistService.get_watchlist(
    str(current_user.id),
)

    return [
        WatchlistResponse(
            id=str(item.id),
            user_id=item.user_id,
            symbol=item.symbol,
            company_name=item.company_name,
            target_price=item.target_price,
            alert_enabled=item.alert_enabled,
            created_at=item.created_at,
        )
        for item in watchlist
    ]

@router.delete(
    "/{watchlist_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_watchlist_item(
    watchlist_id: str,
    current_user: User = Depends(get_current_user),
):
    try:
        await WatchlistService.remove_from_watchlist(
            str(current_user.id),
            watchlist_id
        )

    except ValueError as e:
        raise HTTPException(
            status_code=404,
            detail=str(e),
        )
