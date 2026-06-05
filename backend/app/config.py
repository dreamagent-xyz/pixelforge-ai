import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    MONGO_URL = os.environ.get("MONGO_URL", "mongodb://127.0.0.1:27017")
    DB_NAME = os.environ.get("DB_NAME", "pixelforge_db")
    ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "soul@123soul@123soul@123soul@123soul@123soul@123")
    DATA_DIR = Path(os.environ.get("DATA_DIR", "/home/ubuntu/PIXELFORGE_AI/data"))
    MODELS_DIR = Path(os.environ.get("MODELS_DIR", "/home/ubuntu/PIXELFORGE_AI/models"))
    MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", 100))
    PROCESSING_TIMEOUT = int(os.environ.get("PROCESSING_TIMEOUT", 300))
    CLEANUP_DAYS = int(os.environ.get("CLEANUP_DAYS", 30))
    GPU_ENABLED = os.environ.get("GPU_ENABLED", "auto")
    TIER_OVERRIDE = os.environ.get("TIER_OVERRIDE", "auto")
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", 8888))

    UPLOAD_DIR = DATA_DIR / "uploads" / "original"
    ENHANCED_DIR = DATA_DIR / "uploads" / "enhanced"
    TEMP_DIR = DATA_DIR / "uploads" / "temp"
    THUMB_DIR = DATA_DIR / "uploads" / "thumbnails"
    LOGS_DIR = DATA_DIR / "logs"
    BACKUP_DIR = DATA_DIR / "backups"

    @classmethod
    def ensure_dirs(cls):
        for d in [cls.DATA_DIR, cls.UPLOAD_DIR, cls.ENHANCED_DIR, cls.TEMP_DIR,
                  cls.THUMB_DIR, cls.LOGS_DIR, cls.BACKUP_DIR, cls.MODELS_DIR]:
            d.mkdir(parents=True, exist_ok=True)

settings = Settings()
settings.ensure_dirs()
