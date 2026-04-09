from datetime import datetime
from pydantic import BaseModel, Field

class ProductDB(BaseModel):
    name: str
    description: str
    price: float
    cost_price: float  # Only Managers/Staff should see this
    stock: int
    category: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True