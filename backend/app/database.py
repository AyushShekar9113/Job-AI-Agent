"""MongoDB database connection and initialization"""

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class Database:
    """MongoDB database manager"""
    
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect_db(cls):
        """Connect to MongoDB"""
        try:
            cls.client = AsyncIOMotorClient(settings.mongodb_url)
            cls.db = cls.client[settings.mongodb_db_name]
            
            # Test connection
            await cls.client.admin.command('ping')
            logger.info(f"Connected to MongoDB: {settings.mongodb_db_name}")
            
            # Create indexes
            await cls.create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            logger.info("Closed MongoDB connection")
    
    @classmethod
    async def create_indexes(cls):
        """Create database indexes for performance"""
        if cls.db is None:
            return
        
        # Users collection indexes
        await cls.db.users.create_index("email", unique=True)
        
        # Resumes collection indexes
        await cls.db.resumes.create_index("user_id")
        
        # Jobs collection indexes
        await cls.db.jobs.create_index("title")
        await cls.db.jobs.create_index("company")
        await cls.db.jobs.create_index("discovered_at")
        await cls.db.jobs.create_index("url", unique=True)
        
        # Applications collection indexes
        await cls.db.applications.create_index("user_id")
        await cls.db.applications.create_index("job_id")
        await cls.db.applications.create_index([("user_id", 1), ("job_id", 1)], unique=True)
        
        # Analytics collection indexes
        await cls.db.analytics.create_index("user_id")
        await cls.db.analytics.create_index("week_start")
        
        logger.info("Created database indexes")
    
    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """Get database instance"""
        if cls.db is None:
            raise RuntimeError("Database not initialized. Call connect_db() first.")
        return cls.db


# Dependency for FastAPI routes
async def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency to get database instance"""
    return Database.get_db()
