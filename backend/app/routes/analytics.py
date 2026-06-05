from fastapi import APIRouter, Depends
from app.services.auth_service import require_auth
from app.services import analytics_service

router = APIRouter(prefix="/api/v1/analytics", tags=["analytics"])


@router.get("/overview")
async def overview(user=Depends(require_auth)):
    return await analytics_service.overview()


@router.get("/processing")
async def processing(user=Depends(require_auth), days: int = 30):
    return {
        "timeseries": await analytics_service.processing_timeseries(days=days),
        "distribution": await analytics_service.enhancement_distribution(),
    }


@router.get("/storage")
async def storage(user=Depends(require_auth), days: int = 14):
    return {"trend": await analytics_service.storage_trend(days=days)}


@router.get("/errors")
async def errors(user=Depends(require_auth), days: int = 7):
    return {"items": await analytics_service.error_stats(days=days)}
