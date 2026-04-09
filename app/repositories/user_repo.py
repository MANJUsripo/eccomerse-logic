from app.db.mongodb import db_manager
from app.models.user_model import UserDB
from bson import ObjectId

class UserRepository:
    @staticmethod
    async def get_by_email(email: str):
        user = await db_manager.db["users"].find_one({"email": email})
        return user

    @staticmethod
    async def get_by_id(user_id: str):
        user = await db_manager.db["users"].find_one({"_id": ObjectId(user_id)})
        return user

    @staticmethod
    async def create(user_data: dict):
        result = await db_manager.db["users"].insert_one(user_data)
        # Return the created document
        return await db_manager.db["users"].find_one({"_id": result.inserted_id})