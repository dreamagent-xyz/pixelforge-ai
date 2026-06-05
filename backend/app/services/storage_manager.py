import hashlib
import os
import shutil
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image
from app.config import settings


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:32]


def file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()[:32]


def date_subdir() -> Path:
    now = datetime.now(timezone.utc)
    return Path(f"{now.year:04d}/{now.month:02d}/{now.day:02d}")


def save_original(content: bytes, filename: str) -> dict:
    sub = date_subdir()
    target_dir = settings.UPLOAD_DIR / sub
    target_dir.mkdir(parents=True, exist_ok=True)
    h = hash_bytes(content)
    ext = Path(filename).suffix.lower() or ".png"
    fname = f"{h}{ext}"
    full = target_dir / fname
    if not full.exists():
        full.write_bytes(content)
    rel = str(full.relative_to(settings.DATA_DIR))
    # thumbnail
    thumb_path = make_thumbnail(full)
    # dims
    try:
        with Image.open(full) as im:
            w, h_, fmt = im.size[0], im.size[1], (im.format or "").lower()
    except Exception:
        w, h_, fmt = 0, 0, ""
    return {
        "path": rel,
        "abs_path": str(full),
        "thumb": str(thumb_path.relative_to(settings.DATA_DIR)) if thumb_path else None,
        "hash": h,
        "size": full.stat().st_size,
        "width": w,
        "height": h_,
        "format": fmt or ext.lstrip("."),
    }


def make_thumbnail(src: Path, size=320) -> Path:
    try:
        sub = src.parent.relative_to(settings.UPLOAD_DIR) if src.is_relative_to(settings.UPLOAD_DIR) else date_subdir()
    except Exception:
        sub = date_subdir()
    out_dir = settings.THUMB_DIR / sub
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / src.name
    try:
        with Image.open(src) as im:
            im.thumbnail((size, size))
            im.convert("RGB").save(out, "JPEG", quality=82)
        return out
    except Exception:
        return None


def save_enhanced(pil_img, original_hash: str, job_id: str, fmt="png", quality=92) -> dict:
    sub = date_subdir()
    out_dir = settings.ENHANCED_DIR / sub
    out_dir.mkdir(parents=True, exist_ok=True)
    fmt = fmt.lower()
    ext = "jpg" if fmt in ("jpg", "jpeg") else fmt
    fname = f"{original_hash}_{job_id}.{ext}"
    full = out_dir / fname
    save_kwargs = {}
    if ext == "jpg":
        pil_img = pil_img.convert("RGB")
        save_kwargs = {"quality": quality, "optimize": True, "progressive": True}
    elif ext == "webp":
        save_kwargs = {"quality": quality, "method": 6}
    elif ext == "png":
        save_kwargs = {"optimize": True}
    pil_img.save(full, **save_kwargs)
    thumb = make_thumbnail(full)
    return {
        "path": str(full.relative_to(settings.DATA_DIR)),
        "abs_path": str(full),
        "thumb": str(thumb.relative_to(settings.DATA_DIR)) if thumb else None,
        "size": full.stat().st_size,
        "format": ext,
        "width": pil_img.size[0],
        "height": pil_img.size[1],
    }


def storage_usage() -> dict:
    def folder_size(p: Path):
        if not p.exists():
            return 0
        return sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
    orig = folder_size(settings.UPLOAD_DIR)
    enh = folder_size(settings.ENHANCED_DIR)
    th = folder_size(settings.THUMB_DIR)
    temp = folder_size(settings.TEMP_DIR)
    bk = folder_size(settings.BACKUP_DIR)
    total = orig + enh + th + temp + bk
    return {
        "original_bytes": orig,
        "enhanced_bytes": enh,
        "thumbnail_bytes": th,
        "temp_bytes": temp,
        "backup_bytes": bk,
        "total_bytes": total,
    }


def cleanup_temp(days: int = None) -> int:
    import time
    days = days or settings.CLEANUP_DAYS
    cutoff = time.time() - (days * 86400)
    removed = 0
    if not settings.TEMP_DIR.exists():
        return 0
    for f in settings.TEMP_DIR.rglob("*"):
        if f.is_file() and f.stat().st_mtime < cutoff:
            try:
                f.unlink()
                removed += 1
            except Exception:
                pass
    return removed


def resolve(rel: str) -> Path:
    p = (settings.DATA_DIR / rel).resolve()
    # safety: must stay inside DATA_DIR
    if not str(p).startswith(str(settings.DATA_DIR.resolve())):
        raise ValueError("Path traversal blocked")
    return p
