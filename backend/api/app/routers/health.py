from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.core.database import mongodb_is_healthy

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("/")
async def health_check():
    database_healthy = await mongodb_is_healthy()
    if not database_healthy:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable.",
        )

    return {
        "status": "healthy",
        "database": "connected",
        "version": settings.version,
        "environment": settings.environment,
    }
