from pydantic import BaseModel, Field, BeforeValidator, ConfigDict, PlainSerializer
from typing import List, Annotated, Optional, Dict, Any
from datetime import datetime

# 🎯 ObjectId to String Serializer
PyObjectId = Annotated[
    str, 
    BeforeValidator(str), 
    PlainSerializer(lambda x: str(x), return_type=str)
]

class OrderItem(BaseModel):
    product_id: str
    quantity: int
    name: str
    price: float

class OrderCreate(BaseModel):
    items: List[OrderItem]
    total_amount: float

class OrderResponse(BaseModel):
    id: PyObjectId = Field(alias="_id")
    # 🎯 Made Optional to prevent validation crashes if data is slightly inconsistent
    customer_id: Optional[str] = None 
    items: List[Dict[str, Any]]
    total_amount: float
    status: str = "Pending" 
    created_at: datetime
    # Fields populated by the $lookup join
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)