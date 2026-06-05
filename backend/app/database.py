from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings

client = AsyncIOMotorClient(settings.MONGO_URL)
db = client[settings.DB_NAME]

# Collections
images = db.images
jobs = db.jobs
batch_jobs = db.batch_jobs
users = db.users
tokens = db.tokens
system_events = db.system_events
system_metrics = db.system_metrics
alerts = db.alerts
backups = db.backups
webhooks = db.webhooks
processing_history = db.processing_history

async def init_indexes():
    await images.create_index("user_id")
    await images.create_index("hash")
    await images.create_index("created_at")
    await jobs.create_index("user_id")
    await jobs.create_index("status")
    await jobs.create_index("created_at")
    await system_events.create_index("created_at")
    await system_metrics.create_index("timestamp")
    await tokens.create_index("token", unique=True)
