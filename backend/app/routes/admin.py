from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.auth_service import require_auth, generate_token
from app.database import tokens, users, system_events, alerts, processing_history, jobs
from app.services.storage_manager import storage_usage, cleanup_temp
from app.config import settings

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])


@router.get("/tokens")
async def list_tokens(user=Depends(require_auth)):
    cur = tokens.find().sort("created_at", -1)
    items = await cur.to_list(200)
    for d in items:
        d.pop("_id", None)
        # mask token
        if d.get("token"):
            t = d["token"]
            d["token_masked"] = t[:6] + "..." + t[-4:] if len(t) > 12 else t
    return {"items": items}


class TokenIn(BaseModel):
    name: str = "api-token"
    role: str = "admin"


@router.post("/tokens")
async def create_token(body: TokenIn, user=Depends(require_auth)):
    tok = generate_token()
    doc = {
        "token": tok,
        "name": body.name,
        "user_id": user["user_id"],
        "role": body.role,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "revoked": False,
    }
    await tokens.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.delete("/tokens/{token_name}")
async def revoke_token(token_name: str, user=Depends(require_auth)):
    res = await tokens.update_one({"name": token_name}, {"$set": {"revoked": True}})
    return {"ok": True, "modified": res.modified_count}


@router.get("/logs")
async def get_logs(user=Depends(require_auth), limit: int = 100):
    cur = system_events.find().sort("created_at", -1).limit(limit)
    items = await cur.to_list(limit)
    for d in items:
        d.pop("_id", None)
    return {"items": items}


@router.get("/alerts")
async def get_alerts(user=Depends(require_auth)):
    cur = alerts.find({"resolved": {"$ne": True}}).sort("created_at", -1).limit(100)
    items = await cur.to_list(100)
    for d in items:
        d.pop("_id", None)
    return {"items": items}


@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, user=Depends(require_auth)):
    await alerts.update_one({"id": alert_id}, {"$set": {"resolved": True,
                                                          "resolved_at": datetime.now(timezone.utc).isoformat()}})
    return {"ok": True}


@router.get("/storage")
async def storage_stats(user=Depends(require_auth)):
    return storage_usage()


@router.post("/cleanup")
async def trigger_cleanup(user=Depends(require_auth)):
    removed = cleanup_temp()
    await system_events.insert_one({
        "event_type": "cleanup",
        "user_id": user["user_id"],
        "description": f"Cleaned {removed} temp files",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"removed": removed}


@router.get("/config")
async def get_config(user=Depends(require_auth)):
    return {
        "max_upload_mb": settings.MAX_UPLOAD_MB,
        "processing_timeout": settings.PROCESSING_TIMEOUT,
        "cleanup_days": settings.CLEANUP_DAYS,
        "gpu_enabled": settings.GPU_ENABLED,
        "tier_override": settings.TIER_OVERRIDE,
        "data_dir": str(settings.DATA_DIR),
    }


@router.get("/history")
async def processing_history_log(user=Depends(require_auth), limit: int = 100):
    cur = processing_history.find().sort("timestamp", -1).limit(limit)
    items = await cur.to_list(limit)
    for d in items:
        d.pop("_id", None)
    return {"items": items}
