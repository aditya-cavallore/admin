from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import settings


class _MongoManager:
    client: AsyncIOMotorClient | None = None
    db: AsyncIOMotorDatabase | None = None


mongo = _MongoManager()


async def connect_to_mongo() -> None:
    mongo.client = AsyncIOMotorClient(settings.mongodb_uri)
    mongo.db = mongo.client[settings.mongodb_db]
    await _ensure_indexes()


async def close_mongo_connection() -> None:
    if mongo.client is not None:
        mongo.client.close()
        mongo.client = None
        mongo.db = None


def get_database() -> AsyncIOMotorDatabase:
    if mongo.db is None:
        raise RuntimeError("Database not initialized. Did the app start up correctly?")
    return mongo.db


async def _ensure_indexes() -> None:
    db = get_database()
    await db.users.create_index("email", unique=True)
    await db.horses.create_index("name")
    await db.horses.create_index("status")
    await db.leg_images.create_index("horse_id")
    await db.leg_images.create_index("captured_date")
    await db.leg_images.create_index(
        [("horse_id", 1), ("captured_date", 1), ("session", 1), ("leg", 1)]
    )
    await db.training_sessions.create_index("horse_id")
    await db.training_sessions.create_index("date")
