import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from app.services.auth_service import require_auth
from app.services.storage_manager import save_original, resolve
from app.database import images, jobs
from app.config import settings

router = APIRouter(prefix="/api/v1/images", tags=["images"])


@router.get("")
async def list_images(user=Depends(require_auth), limit: int = 50, skip: int = 0,
                       q: str = None):
    flt = {"deleted_at": None}
    if q:
        flt["filename"] = {"$regex": q, "$options": "i"}
    cur = images.find(flt).sort("created_at", -1).skip(skip).limit(limit)
    docs = await cur.to_list(limit)
    for d in docs:
        d.pop("_id", None)
    total = await images.count_documents(flt)
    return {"items": docs, "total": total}


@router.post("/upload")
async def upload_image(file: UploadFile = File(...), user=Depends(require_auth)):
    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(413, f"File too large (max {settings.MAX_UPLOAD_MB}MB)")
    # validate it's an image
    ext = (file.filename or "").lower().split(".")[-1]
    allowed = {"png", "jpg", "jpeg", "webp", "bmp", "tiff", "gif"}
    if ext not in allowed:
        raise HTTPException(400, f"Unsupported format: {ext}")
    info = save_original(content, file.filename or f"upload.{ext}")
    image_id = str(uuid.uuid4())
    doc = {
        "id": image_id,
        "user_id": user["user_id"],
        "filename": file.filename,
        "original_path": info["path"],
        "thumb_path": info["thumb"],
        "size_bytes": info["size"],
        "width": info["width"],
        "height": info["height"],
        "format": info["format"],
        "hash": info["hash"],
        "tags": [],
        "created_at": datetime.now(timezone.utc).isoformat(),
        "deleted_at": None,
    }
    await images.insert_one(doc)
    doc.pop("_id", None)
    return doc


@router.get("/{image_id}")
async def get_image(image_id: str, user=Depends(require_auth)):
    doc = await images.find_one({"id": image_id})
    if not doc:
        raise HTTPException(404)
    doc.pop("_id", None)
    return doc


@router.get("/{image_id}/download")
async def download_original(image_id: str, user=Depends(require_auth)):
    doc = await images.find_one({"id": image_id})
    if not doc:
        raise HTTPException(404)
    p = resolve(doc["original_path"])
    return FileResponse(str(p), filename=doc.get("filename") or p.name)


@router.delete("/{image_id}")
async def delete_image(image_id: str, user=Depends(require_auth)):
    doc = await images.find_one({"id": image_id})
    if not doc:
        raise HTTPException(404)
    await images.update_one({"id": image_id}, {"$set": {"deleted_at": datetime.now(timezone.utc).isoformat()}})
    try:
        resolve(doc["original_path"]).unlink(missing_ok=True)
    except Exception:
        pass
    return {"ok": True}


@router.post("/{image_id}/tags")
async def set_tags(image_id: str, tags: list[str], user=Depends(require_auth)):
    await images.update_one({"id": image_id}, {"$set": {"tags": tags}})
    return {"ok": True}


@router.get("/file/{rel_path:path}")
async def serve_file(rel_path: str, token: str = Query(None), authorization: str = None):
    # Allow token via query for image src
    from app.services.auth_service import validate_token
    await validate_token(token)
    p = resolve(rel_path)
    if not p.exists():
        raise HTTPException(404)
    return FileResponse(str(p))
