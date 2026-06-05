import asyncio
import time
import uuid
from datetime import datetime, timezone
from app.database import jobs, processing_history, images
from app.services.ai_models import apply_enhancement
from app.services.storage_manager import save_enhanced, resolve
from app.utils.logger import log

_queue: asyncio.Queue = None
_running = False
_workers: list = []
_now_processing: dict = {}


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def get_queue():
    global _queue
    if _queue is None:
        _queue = asyncio.Queue()
    return _queue


async def enqueue_job(job_id: str):
    q = get_queue()
    await q.put(job_id)


async def worker(idx: int):
    q = get_queue()
    log.info(f"worker-{idx} ready")
    while True:
        job_id = await q.get()
        try:
            await _process_job(job_id)
        except Exception as e:
            log.exception(f"worker-{idx} error on {job_id}: {e}")
            await jobs.update_one(
                {"id": job_id},
                {"$set": {"status": "failed", "error_message": str(e), "completed_at": now_iso()}}
            )
        finally:
            _now_processing.pop(job_id, None)
            q.task_done()


async def _process_job(job_id: str):
    job = await jobs.find_one({"id": job_id})
    if not job:
        return
    if job.get("status") == "cancelled":
        return
    _now_processing[job_id] = time.time()
    await jobs.update_one({"id": job_id}, {"$set": {"status": "processing", "started_at": now_iso()}})
    await processing_history.insert_one({
        "job_id": job_id, "event": "started", "details": {}, "timestamp": now_iso()
    })

    img = await images.find_one({"id": job["image_id"]})
    if not img:
        raise RuntimeError("Image not found")

    input_path = str(resolve(img["original_path"]))
    settings_dict = job.get("settings") or {}
    enh_type = job["enhancement_type"]

    t0 = time.time()
    out_pil, meta = apply_enhancement(input_path, enh_type, settings_dict)
    dt_ms = int((time.time() - t0) * 1000)

    out_fmt = settings_dict.get("output_format", "png")
    out_quality = settings_dict.get("output_quality", 92)
    saved = save_enhanced(out_pil, img["hash"], job_id, fmt=out_fmt, quality=out_quality)

    await jobs.update_one({"id": job_id}, {"$set": {
        "status": "completed",
        "output_path": saved["path"],
        "output_thumb": saved["thumb"],
        "output_size": saved["size"],
        "output_width": saved["width"],
        "output_height": saved["height"],
        "output_format": saved["format"],
        "processing_time_ms": dt_ms,
        "quality_score": meta["quality"]["score"],
        "metadata": meta,
        "completed_at": now_iso(),
    }})
    await processing_history.insert_one({
        "job_id": job_id, "event": "completed",
        "details": {"time_ms": dt_ms, "quality": meta["quality"]},
        "timestamp": now_iso()
    })


async def start_workers(n: int = 2):
    global _running, _workers
    if _running:
        return
    _running = True
    for i in range(n):
        t = asyncio.create_task(worker(i))
        _workers.append(t)
    # On startup, requeue any queued jobs that were waiting
    async for j in jobs.find({"status": "queued"}):
        await enqueue_job(j["id"])


async def queue_stats():
    q = get_queue()
    waiting = q.qsize() if _queue else 0
    in_progress = len(_now_processing)
    return {"waiting": waiting, "in_progress": in_progress}
