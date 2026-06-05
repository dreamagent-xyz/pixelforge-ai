from datetime import datetime, timezone, timedelta
from app.database import jobs, images, system_events, system_metrics


async def overview():
    total_images = await images.count_documents({})
    total_jobs = await jobs.count_documents({})
    completed = await jobs.count_documents({"status": "completed"})
    failed = await jobs.count_documents({"status": "failed"})
    queued = await jobs.count_documents({"status": "queued"})
    processing = await jobs.count_documents({"status": "processing"})
    # average processing time
    pipeline = [
        {"$match": {"status": "completed", "processing_time_ms": {"$gt": 0}}},
        {"$group": {"_id": None, "avg": {"$avg": "$processing_time_ms"}, "sum": {"$sum": "$processing_time_ms"}}}
    ]
    avg_doc = await jobs.aggregate(pipeline).to_list(1)
    avg_ms = int(avg_doc[0]["avg"]) if avg_doc else 0
    total_ms = int(avg_doc[0]["sum"]) if avg_doc else 0
    success_rate = (completed / total_jobs * 100) if total_jobs else 0
    return {
        "total_images": total_images,
        "total_jobs": total_jobs,
        "completed": completed,
        "failed": failed,
        "queued": queued,
        "processing": processing,
        "avg_processing_ms": avg_ms,
        "total_processing_ms": total_ms,
        "success_rate": round(success_rate, 2),
    }


async def processing_timeseries(days=30):
    """Group completed jobs by day."""
    since = datetime.now(timezone.utc) - timedelta(days=days)
    pipeline = [
        {"$match": {"created_at": {"$gte": since.isoformat()}}},
        {"$group": {
            "_id": {"$substr": ["$created_at", 0, 10]},
            "count": {"$sum": 1},
            "avg_time_ms": {"$avg": "$processing_time_ms"},
        }},
        {"$sort": {"_id": 1}},
    ]
    rows = await jobs.aggregate(pipeline).to_list(1000)
    return [{"date": r["_id"], "count": r["count"], "avg_time_ms": int(r["avg_time_ms"] or 0)} for r in rows]


async def enhancement_distribution():
    pipeline = [
        {"$group": {"_id": "$enhancement_type", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
    ]
    rows = await jobs.aggregate(pipeline).to_list(50)
    return [{"type": r["_id"], "count": r["count"]} for r in rows]


async def storage_trend(days=14):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    pipeline = [
        {"$match": {"timestamp": {"$gte": since.isoformat()}}},
        {"$group": {
            "_id": {"$substr": ["$timestamp", 0, 13]},
            "disk_percent": {"$avg": "$disk_percent"},
            "ram_percent": {"$avg": "$ram_percent"},
            "cpu_percent": {"$avg": "$cpu_percent"},
        }},
        {"$sort": {"_id": 1}},
    ]
    rows = await system_metrics.aggregate(pipeline).to_list(1000)
    return [{
        "hour": r["_id"],
        "disk_percent": round(r["disk_percent"] or 0, 2),
        "ram_percent": round(r["ram_percent"] or 0, 2),
        "cpu_percent": round(r["cpu_percent"] or 0, 2),
    } for r in rows]


async def error_stats(days=7):
    since = datetime.now(timezone.utc) - timedelta(days=days)
    pipeline = [
        {"$match": {"status": "failed", "created_at": {"$gte": since.isoformat()}}},
        {"$group": {"_id": "$error_message", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 20},
    ]
    rows = await jobs.aggregate(pipeline).to_list(50)
    return [{"error": r["_id"] or "Unknown", "count": r["count"]} for r in rows]
