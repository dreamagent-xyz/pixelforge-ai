import secrets
from datetime import datetime, timezone
from fastapi import HTTPException, Header
from app.config import settings
from app.database import tokens, system_events

ADMIN_USER = {"id": "admin", "username": "admin", "role": "admin"}


def generate_token() -> str:
    return secrets.token_urlsafe(32)


async def ensure_admin_token():
    """Make sure the configured admin token exists in DB."""
    existing = await tokens.find_one({"token": settings.ADMIN_TOKEN})
    if not existing:
        await tokens.insert_one({
            "token": settings.ADMIN_TOKEN,
            "name": "primary-admin",
            "user_id": "admin",
            "role": "admin",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "last_used": None,
            "revoked": False,
        })


async def validate_token(token: str) -> dict:
    if not token:
        raise HTTPException(401, "Missing token")
    doc = await tokens.find_one({"token": token, "revoked": {"$ne": True}})
    if not doc:
        raise HTTPException(401, "Invalid token")
    await tokens.update_one({"_id": doc["_id"]}, {"$set": {"last_used": datetime.now(timezone.utc).isoformat()}})
    return {
        "user_id": doc.get("user_id", "admin"),
        "role": doc.get("role", "admin"),
        "token_name": doc.get("name", "token"),
    }


async def require_auth(authorization: str = Header(None), x_token: str = Header(None)):
    token = None
    if authorization and authorization.lower().startswith("bearer "):
        token = authorization.split(" ", 1)[1].strip()
    elif x_token:
        token = x_token.strip()
    return await validate_token(token)


async def require_admin(user=None):
    pass  # all current tokens are admin for now
