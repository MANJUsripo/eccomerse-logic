from app.repositories.order_repo import OrderRepository
from app.repositories.product_repo import ProductRepository
from app.schemas.order_schema import OrderCreate
from fastapi import HTTPException
from datetime import datetime

class OrderService:
    @staticmethod
    async def place_order(user_id: str, order_in: OrderCreate):
        total_amount = 0
        total_cost_basis = 0
        order_items = []

        for item in order_in.items:
            # 1. Fetch Product
            product = await ProductRepository.get_by_id(item.product_id)
            if not product or product["stock"] < item.quantity:
                raise HTTPException(status_code=400, detail=f"Product {item.product_id} out of stock")

            # 2. Financial Calculations
            total_amount += product["price"] * item.quantity
            total_cost_basis += product["cost_price"] * item.quantity

            # 3. Reduce Stock in DB
            new_stock = product["stock"] - item.quantity
            await ProductRepository.update(item.product_id, {"stock": new_stock})

            order_items.append({
                "product_id": item.product_id,
                "name": product["name"],
                "quantity": item.quantity,
                "price_at_purchase": product["price"]
            })

        # 4. Save Order
        order_doc = {
            "customer_id": user_id,
            "items": order_items,
            "total_amount": total_amount,
            "total_cost_basis": total_cost_basis,
            "status": "completed",
            "created_at": datetime.utcnow()
        }
        return await OrderRepository.create(order_doc)