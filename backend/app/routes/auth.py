from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.services.auth_service import validate_token, require_auth, generate_token
from app.database import tokens, system_events
from datetime import datetime, timezone

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


class LoginIn(BaseModel):
    token: str


@router.post("/login")
async def login(body: LoginIn):
    user = await validate_token(body.token)
    await system_events.insert_one({
        "event_type": "login",
        "user_id": user["user_id"],
        "description": f"Login by {user['token_name']}",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"ok": True, "user": user, "token": body.token}


@router.post("/validate")
async def validate(user=Depends(require_auth)):
    return {"ok": True, "user": user}


@router.post("/logout")
async def logout(user=Depends(require_auth)):
    await system_events.insert_one({
        "event_type": "logout",
        "user_id": user["user_id"],
        "description": "Logout",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    return {"ok": True}
