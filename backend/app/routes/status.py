import time
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from app.services.auth_service import require_auth
from app.services.gpu_manager import gpu_manager
from app.services.queue_manager import queue_stats
from app.services.storage_manager import storage_usage
from app.database import jobs, system_metrics

router = APIRouter(prefix="/api/v1/status", tags=["status"])

START_TIME = time.time()


@router.get("")
async def system_status(user=Depends(require_auth)):
    info = gpu_manager.system_info()
    q = await queue_stats()
    storage = storage_usage()
    completed_today = await jobs.count_documents({
        "status": "completed",
        "created_at": {"$gte": datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00")}
    })
    failed_today = await jobs.count_documents({
        "status": "failed",
        "created_at": {"$gte": datetime.now(timezone.utc).strftime("%Y-%m-%dT00:00:00")}
    })
    uptime = int(time.time() - START_TIME)
    # health score
    score = 100
    if info["cpu_percent"] > 90:
        score -= 20
    if info["ram_percent"] > 90:
        score -= 20
    if info["disk_percent"] > 90:
        score -= 30
    if info.get("gpu") and info["gpu"].get("temperature_c", 0) > 85:
        score -= 20
    score = max(0, score)
    return {
        "hardware": info,
        "queue": q,
        "storage": storage,
        "today": {"completed": completed_today, "failed": failed_today},
        "uptime_seconds": uptime,
        "health_score": score,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/metrics/history")
async def metrics_history(user=Depends(require_auth), limit: int = 60):
    cur = system_metrics.find().sort("timestamp", -1).limit(limit)
    items = await cur.to_list(limit)
    for d in items:
        d.pop("_id", None)
    return {"items": list(reversed(items))}


@router.get("/health")
async def health_check():
    """Public health endpoint (no auth) for monitoring."""
    return {"ok": True, "timestamp": datetime.now(timezone.utc).isoformat()}
