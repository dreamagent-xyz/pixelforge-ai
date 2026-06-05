import asyncio
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings
from app.database import init_indexes, system_metrics, alerts
from app.services.auth_service import ensure_admin_token
from app.services.queue_manager import start_workers
from app.services.gpu_manager import gpu_manager
from app.services.storage_manager import cleanup_temp, storage_usage
from app.utils.logger import log

from app.routes import auth as auth_routes
from app.routes import images as image_routes
from app.routes import jobs as job_routes
from app.routes import admin as admin_routes
from app.routes import status as status_routes
from app.routes import analytics as analytics_routes
from app.routes import webhooks as webhook_routes

scheduler = AsyncIOScheduler()


async def collect_metrics():
    try:
        info = gpu_manager.system_info()
        await system_metrics.insert_one({
            "cpu_percent": info["cpu_percent"],
            "ram_percent": info["ram_percent"],
            "disk_percent": info["disk_percent"],
            "gpu_percent": (info.get("gpu") or {}).get("utilization_pct", 0),
            "gpu_memory_percent": (
                (info.get("gpu") or {}).get("memory_used_mb", 0) /
                max(1, (info.get("gpu") or {}).get("memory_total_mb", 1)) * 100
            ),
            "tier": info["tier"],
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })
        # auto-alert
        if info["disk_percent"] > 90:
            await alerts.insert_one({
                "id": f"disk-{int(datetime.now().timestamp())}",
                "alert_type": "disk_full",
                "severity": "error",
                "message": f"Disk usage at {info['disk_percent']}%",
                "resolved": False,
                "created_at": datetime.now(timezone.utc).isoformat(),
            })
    except Exception as e:
        log.exception(f"metrics collect failed: {e}")


async def daily_cleanup():
    removed = cleanup_temp(settings.CLEANUP_DAYS)
    log.info(f"daily cleanup: removed {removed} temp files")


@asynccontextmanager
async def lifespan(app: FastAPI):
    log.info("Starting PIXELFORGE_AI backend")
    log.info(f"Detected tier: {gpu_manager.tier} | GPU: {gpu_manager.has_gpu} | "
             f"CPUs: {gpu_manager.cpu_count} | RAM: {gpu_manager.total_ram_gb}GB")
    await init_indexes()
    await ensure_admin_token()
    await start_workers(n=2 if gpu_manager.tier == "low" else (3 if gpu_manager.tier == "mid" else 4))
    scheduler.add_job(collect_metrics, "interval", seconds=30)
    scheduler.add_job(daily_cleanup, "cron", hour=3)
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)
    log.info("Backend shutdown")


app = FastAPI(title="PIXELFORGE_AI", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(image_routes.router)
app.include_router(job_routes.router)
app.include_router(admin_routes.router)
app.include_router(status_routes.router)
app.include_router(analytics_routes.router)
app.include_router(webhook_routes.router)


@app.get("/api/v1/info")
async def info():
    return {
        "name": "PIXELFORGE_AI",
        "version": "1.0.0",
        "tier": gpu_manager.tier,
        "has_gpu": gpu_manager.has_gpu,
        "cpu_count": gpu_manager.cpu_count,
        "ram_gb": gpu_manager.total_ram_gb,
    }


@app.get("/api/v1/health")
async def health():
    return {"ok": True, "tier": gpu_manager.tier}
