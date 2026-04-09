from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings

class Database:
    client: AsyncIOMotorClient = None
    db = None

# We initialize the manager here
db_manager = Database()

async def connect_to_mongo():
    """This is the function the error is complaining about"""
    db_manager.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db_manager.db = db_manager.client[settings.DATABASE_NAME]
    print(f"🚀 Connected to MongoDB: {settings.DATABASE_NAME}")

async def close_mongo_connection():
    """This is the other function used in main.py"""
    if db_manager.client:
        db_manager.client.close()
        print("💤 MongoDB connection closed.")

def get_database():
    return db_manager.db