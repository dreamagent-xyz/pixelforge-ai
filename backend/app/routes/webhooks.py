import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.auth_service import require_auth
from app.database import webhooks

router = APIRouter(prefix="/api/v1/webhooks", tags=["webhooks"])


class WebhookIn(BaseModel):
    url: str
    events: list[str] = ["job.completed", "job.failed", "batch.completed"]
    name: str = "webhook"
    secret: str = ""


@router.get("")
async def list_webhooks(user=Depends(require_auth)):
    cur = webhooks.find().sort("created_at", -1)
    items = await cur.to_list(100)
    for d in items:
        d.pop("_id", None)
    return {"items": items}


@router.post("")
async def create_webhook(body: WebhookIn, user=Depends(require_auth)):
    doc = {
        "id": str(uuid.uuid4()),
        "url": body.url,
        "events": body.events,
        "name": body.name,
        "secret": body.secret,
        "active": True,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    await webhooks.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.delete("/{webhook_id}")
async def delete_webhook(webhook_id: str, user=Depends(require_auth)):
    await webhooks.delete_one({"id": webhook_id})
    return {"ok": True}
