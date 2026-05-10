from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from app.core.config import get_settings
from app.models.content import MicroLearningContent, RoadmapStructure
from app.models.user import UserProgress, Badge
import logging

settings = get_settings()

async def init_db():
    """Initialize MongoDB connection and Beanie ODM"""
    try:
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        db = client[settings.DATABASE_NAME]
        
        # Initialize Beanie with all document models
        await init_beanie(
            database=db,
            document_models=[
                MicroLearningContent,
                RoadmapStructure,
                UserProgress,
                Badge
            ]
        )
        
        logging.info("MongoDB connected and Beanie initialized successfully.")
    except Exception as e:
        logging.error(f"Database initialization failed: {e}")
        raise e
