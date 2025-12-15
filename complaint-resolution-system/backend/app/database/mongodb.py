"""
MongoDB Database Connection
"""

from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

# Global MongoDB client
mongodb_client: AsyncIOMotorClient = None


async def connect_to_mongo():
    """Connect to MongoDB"""
    global mongodb_client
    mongodb_client = AsyncIOMotorClient(settings.MONGODB_URL)
    print(f"Connected to MongoDB at {settings.MONGODB_URL}")


async def close_mongo_connection():
    """Close MongoDB connection"""
    global mongodb_client
    if mongodb_client:
        mongodb_client.close()
        print("MongoDB connection closed")


def get_database():
    """Get database instance"""
    return mongodb_client[settings.MONGODB_DB_NAME]
