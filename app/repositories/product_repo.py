from app.db.mongodb import db_manager
from bson import ObjectId


class ProductRepository:
    @staticmethod
    async def get_all():
        # 💡 Removed the strict filter so you can see your data immediately
        cursor = db_manager.db["products"].find({})
        return await cursor.to_list(length=100)

    @staticmethod
    async def get_by_id(product_id: str):
        return await db_manager.db["products"].find_one({"_id": ObjectId(product_id)})

    @staticmethod
    async def create(product_data: dict):
        # 💡 Ensure every new product is marked as active
        product_data["is_active"] = True 
        result = await db_manager.db["products"].insert_one(product_data)
        return await db_manager.db["products"].find_one({"_id": result.inserted_id})

    @staticmethod
    async def update(product_id: str, update_data: dict):
        await db_manager.db["products"].update_one(
            {"_id": ObjectId(product_id)}, {"$set": update_data}
        )
        return await ProductRepository.get_by_id(product_id)
        
    @staticmethod
    async def delete(product_id: str):
        return await db_manager.db["products"].delete_one({"_id": ObjectId(product_id)})
    
