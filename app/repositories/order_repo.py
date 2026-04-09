from app.db.mongodb import db_manager
from bson import ObjectId
from datetime import datetime

class OrderRepository:
    
    @staticmethod
    def _format_id(doc):
        """Helper to convert MongoDB ObjectId to string for FastAPI serialization."""
        if doc and "_id" in doc:
            doc["_id"] = str(doc["_id"])
        return doc

    @staticmethod
    async def create(order_data: dict):
        """Saves a new order with a timestamp and default status."""
        if "created_at" not in order_data:
            order_data["created_at"] = datetime.utcnow()
        if "status" not in order_data:
            order_data["status"] = "Pending"
            
        result = await db_manager.db["orders"].insert_one(order_data)
        new_order = await db_manager.db["orders"].find_one({"_id": result.inserted_id})
        return OrderRepository._format_id(new_order)

    @staticmethod
    async def get_all_orders():
        """Fetches all orders with customer details using an aggregation join."""
        db = db_manager.db
        pipeline = [
            {
                # 🎯 Convert string customer_id to ObjectId for the join
                "$addFields": {
                    "customer_obj_id": { 
                        "$cond": [
                            { "$eq": [{ "$type": "$customer_id" }, "string"] },
                            { "$toObjectId": "$customer_id" },
                            "$customer_id"
                        ]
                    }
                }
            },
            {
                "$lookup": {
                    "from": "users",
                    "localField": "customer_obj_id",
                    "foreignField": "_id",
                    "as": "user_info"
                }
            },
            {
                "$unwind": {
                    "path": "$user_info",
                    "preserveNullAndEmptyArrays": True
                }
            },
            {
                # 🎯 CRITICAL FIX: Explicitly include customer_id to pass Pydantic validation
                "$project": {
                    "_id": 1,
                    "customer_id": 1, 
                    "total_amount": 1,
                    "items": 1,
                    "created_at": 1,
                    "status": 1,
                    "customer_name": { 
                        "$ifNull": ["$user_info.name", { "$ifNull": ["$user_info.email", "$customer_id"] }] 
                    },
                    "customer_email": { "$ifNull": ["$user_info.email", "N/A"] }
                }
            },
            { "$sort": { "created_at": -1 } }
        ]
        cursor = db["orders"].aggregate(pipeline)
        orders = await cursor.to_list(length=100)
        return [OrderRepository._format_id(order) for order in orders]

    @staticmethod
    async def get_orders_by_customer(customer_id: str):
        """Fetches order history for a specific customer."""
        db = db_manager.db
        cursor = db["orders"].find({"customer_id": customer_id}).sort("created_at", -1)
        orders = await cursor.to_list(length=50)
        return [OrderRepository._format_id(order) for order in orders]

    @staticmethod
    async def get_analytics():
        """Aggregates financial data."""
        db = db_manager.db
        pipeline = [
            {
                "$group": {
                    "_id": None,
                    "total_revenue": {"$sum": "$total_amount"},
                    "total_cost": {"$sum": {"$ifNull": ["$total_cost_basis", 0]}},
                    "total_orders": {"$sum": 1}
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "total_revenue": 1,
                    "total_orders": 1,
                    "net_profit": {"$subtract": ["$total_revenue", "$total_cost"]}
                }
            }
        ]
        cursor = db["orders"].aggregate(pipeline)
        result = await cursor.to_list(length=1)
        return result[0] if result else {"total_revenue": 0, "net_profit": 0, "total_orders": 0}