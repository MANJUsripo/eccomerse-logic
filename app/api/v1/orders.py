from fastapi import APIRouter, Depends, status, HTTPException
from app.schemas.order_schema import OrderCreate, OrderResponse
from app.services.order_service import OrderService
from app.api.deps import get_current_user, require_role
from pydantic import BaseModel
from typing import List
from bson import ObjectId
from app.db.mongodb import db_manager # Ensure this is imported

router = APIRouter()

# --- NEW ANALYTICS ENDPOINT ---
@router.get("/analytics", dependencies=[Depends(require_role(["manager"]))])
async def get_order_analytics():
    db = db_manager.db
    
    # Aggregation to calculate totals from all orders
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_amount": {"$sum": "$total_amount"},
                "total_cost_basis": {"$sum": "$total_cost_basis"},
                "total_orders": {"$sum": 1}
            }
        }
    ]
    
    cursor = db["orders"].aggregate(pipeline)
    result = await cursor.to_list(length=1)
    
    if not result:
        return {
            "total_amount": 0,
            "total_cost_basis": 0,
            "total_orders": 0
        }
        
    return result[0]

# --- EXISTING ROUTES ---

@router.get("/my-orders", response_model=list[OrderResponse])
async def get_my_orders(current_user=Depends(get_current_user)):
    from app.repositories.order_repo import OrderRepository
    customer_id = str(current_user.get("_id"))
    return await OrderRepository.get_orders_by_customer(customer_id)

class StatusUpdate(BaseModel):
    status: str

@router.patch("/{order_id}/status", dependencies=[Depends(require_role(["manager", "staff"]))])
async def update_order_status(order_id: str, status_data: StatusUpdate):
    from app.db.mongodb import db_manager
    db = db_manager.db
    try:
        oid = ObjectId(order_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Order ID format")

    result = await db["orders"].update_one(
        {"_id": oid},
        {"$set": {"status": status_data.status}}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": f"Order successfully updated to {status_data.status}"}

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def checkout(order_in: OrderCreate, current_user=Depends(get_current_user)):
    customer_id = str(current_user.get("_id"))
    return await OrderService.place_order(customer_id, order_in)

@router.get("/all", response_model=list[OrderResponse], dependencies=[Depends(require_role(["manager", "staff"]))])
async def get_all_orders():
    from app.repositories.order_repo import OrderRepository
    return await OrderRepository.get_all_orders()