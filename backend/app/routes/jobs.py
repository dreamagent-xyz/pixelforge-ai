import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.services.auth_service import require_auth
from app.services.queue_manager import enqueue_job, queue_stats
from app.services.storage_manager import resolve
from app.services.ai_models import ENHANCEMENTS
from app.database import jobs, images, batch_jobs

router = APIRouter(prefix="/api/v1", tags=["jobs"])


class ProcessIn(BaseModel):
    image_id: str
    enhancement_type: str
    settings: dict = {}
    priority: int = 5


@router.get("/enhancements")
async def list_enhancements(user=Depends(require_auth)):
    return {"items": [{"id": k, **v} for k, v in ENHANCEMENTS.items()]}


@router.post("/process")
async def process(body: ProcessIn, user=Depends(require_auth)):
    img = await images.find_one({"id": body.image_id})
    if not img:
        raise HTTPException(404, "Image not found")
    if body.enhancement_type not in ENHANCEMENTS:
        raise HTTPException(400, "Unknown enhancement_type")
    job_id = str(uuid.uuid4())
    job_doc = {
        "id": job_id,
        "user_id": user["user_id"],
        "image_id": body.image_id,
        "enhancement_type": body.enhancement_type,
        "settings": body.settings,
        "status": "queued",
        "priority": body.priority,
        "error_message": None,
        "output_path": None,
        "processing_time_ms": 0,
        "quality_score": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "started_at": None,
        "completed_at": None,
    }
    await jobs.insert_one(job_doc)
    await enqueue_job(job_id)
    job_doc.pop("_id", None)
    return job_doc


@router.get("/jobs")
async def list_jobs(user=Depends(require_auth), status: str = None, limit: int = 50, skip: int = 0):
    flt = {}
    if status:
        flt["status"] = status
    cur = jobs.find(flt).sort("created_at", -1).skip(skip).limit(limit)
    items = await cur.to_list(limit)
    for d in items:
        d.pop("_id", None)
    total = await jobs.count_documents(flt)
    return {"items": items, "total": total, "queue": await queue_stats()}


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, user=Depends(require_auth)):
    doc = await jobs.find_one({"id": job_id})
    if not doc:
        raise HTTPException(404)
    doc.pop("_id", None)
    return doc


@router.delete("/jobs/{job_id}")
async def cancel_job(job_id: str, user=Depends(require_auth)):
    doc = await jobs.find_one({"id": job_id})
    if not doc:
        raise HTTPException(404)
    if doc["status"] in ("queued", "processing"):
        await jobs.update_one({"id": job_id}, {"$set": {"status": "cancelled",
                                                          "completed_at": datetime.now(timezone.utc).isoformat()}})
    return {"ok": True}


@router.get("/jobs/{job_id}/download")
async def download_enhanced(job_id: str, user=Depends(require_auth)):
    doc = await jobs.find_one({"id": job_id})
    if not doc or not doc.get("output_path"):
        raise HTTPException(404)
    p = resolve(doc["output_path"])
    return FileResponse(str(p), filename=p.name)


# ---------- BATCH ----------
class BatchIn(BaseModel):
    name: str = "Batch"
    image_ids: list[str]
    enhancement_type: str
    settings: dict = {}


@router.post("/batch")
async def create_batch(body: BatchIn, user=Depends(require_auth)):
    if body.enhancement_type not in ENHANCEMENTS:
        raise HTTPException(400, "Unknown enhancement_type")
    batch_id = str(uuid.uuid4())
    job_ids = []
    for img_id in body.image_ids:
        jid = str(uuid.uuid4())
        await jobs.insert_one({
            "id": jid,
            "user_id": user["user_id"],
            "image_id": img_id,
            "batch_id": batch_id,
            "enhancement_type": body.enhancement_type,
            "settings": body.settings,
            "status": "queued",
            "priority": 5,
            "error_message": None,
            "output_path": None,
            "processing_time_ms": 0,
            "quality_score": 0,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "started_at": None,
            "completed_at": None,
        })
        await enqueue_job(jid)
        job_ids.append(jid)
    batch_doc = {
        "id": batch_id,
        "user_id": user["user_id"],
        "name": body.name,
        "enhancement_type": body.enhancement_type,
        "settings": body.settings,
        "image_count": len(body.image_ids),
        "job_ids": job_ids,
        "status": "processing",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await batch_jobs.insert_one(batch_doc)
    batch_doc.pop("_id", None)
    return batch_doc


@router.get("/batch")
async def list_batches(user=Depends(require_auth), limit: int = 30):
    cur = batch_jobs.find().sort("created_at", -1).limit(limit)
    items = await cur.to_list(limit)
    for d in items:
        d.pop("_id", None)
        # compute completion
        done = await jobs.count_documents({"batch_id": d["id"], "status": "completed"})
        failed = await jobs.count_documents({"batch_id": d["id"], "status": "failed"})
        d["completed_count"] = done
        d["failed_count"] = failed
    return {"items": items}


@router.get("/batch/{batch_id}")
async def get_batch(batch_id: str, user=Depends(require_auth)):
    doc = await batch_jobs.find_one({"id": batch_id})
    if not doc:
        raise HTTPException(404)
    doc.pop("_id", None)
    cur = jobs.find({"batch_id": batch_id}).sort("created_at", 1)
    job_list = await cur.to_list(1000)
    for j in job_list:
        j.pop("_id", None)
    doc["jobs"] = job_list
    return doc


@router.post("/batch/{batch_id}/cancel")
async def cancel_batch(batch_id: str, user=Depends(require_auth)):
    await jobs.update_many({"batch_id": batch_id, "status": "queued"},
                            {"$set": {"status": "cancelled"}})
    await batch_jobs.update_one({"id": batch_id}, {"$set": {"status": "cancelled"}})
    return {"ok": True}
