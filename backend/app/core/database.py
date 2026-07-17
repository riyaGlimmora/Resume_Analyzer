from pymongo import AsyncMongoClient
from beanie import init_beanie

from app.core.config import settings
from app.models.user import User
from app.models.resume import Resume
from app.models.analysis import Analysis
from app.models.interview_set import InterviewSet

# Note: Motor (MongoDB's old async driver) is deprecated as of May 2025.
# Beanie 2.x uses PyMongo's native AsyncMongoClient instead, which is the
# currently supported path going forward.
_client: AsyncMongoClient | None = None


async def init_db() -> None:
    """Called once at app startup to connect to MongoDB and register Beanie documents."""
    global _client
    _client = AsyncMongoClient(settings.mongo_uri)
    database = _client[settings.mongo_db_name]

    await init_beanie(
        database=database,
        document_models=[User, Resume, Analysis, InterviewSet],
    )


async def close_db() -> None:
    """Called at app shutdown to release the connection cleanly."""
    if _client:
        await _client.close()
