from pydantic import BaseModel, Field, BeforeValidator, ConfigDict, PlainSerializer
from typing import Optional, Annotated, List

# Converts MongoDB ObjectId to string for the Frontend
PyObjectId = Annotated[str, BeforeValidator(str), PlainSerializer(lambda x: str(x), return_type=str)]

class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    stock: int
    category: str
    images: List[str] = [] # 🎯 Crucial: Defaults to empty list

class ProductCreate(ProductBase):
    cost_price: float

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    cost_price: Optional[float] = None
    category: Optional[str] = None
    images: Optional[List[str]] = None

class ProductResponse(ProductBase):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    cost_price: float = 0.0
    
    model_config = ConfigDict(
        populate_by_name=True,
        from_attributes=True
    )