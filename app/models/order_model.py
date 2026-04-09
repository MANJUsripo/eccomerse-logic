from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field

class OrderItemInternal(BaseModel):
    product_id: str
    name: str
    quantity: int
    price_at_purchase: float

class OrderDB(BaseModel):
    customer_id: str
    items: List[OrderItemInternal]
    total_amount: float
    total_cost_basis: float  # Critical for Manager Profit/Loss reports
    status: str = "completed"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        # Allows the model to work with MongoDB's ObjectId if needed
        arbitrary_types_allowed = True