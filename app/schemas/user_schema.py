from pydantic import BaseModel, EmailStr, Field, BeforeValidator
from typing import Annotated
from enum import Enum

# Helper to convert MongoDB ObjectId to a string so FastAPI can read it
PyObjectId = Annotated[str, BeforeValidator(str)]

class UserRole(str, Enum):
    CUSTOMER = "customer"
    STAFF = "staff"
    MANAGER = "manager"

# 1. Used for POST /register
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    role: UserRole = UserRole.CUSTOMER

# 2. Used for POST /login
class UserLogin(BaseModel):
    email: EmailStr
    password: str

# 3. Used for the API Response (Hides password)
class UserResponse(BaseModel):
    id: PyObjectId = Field(..., alias="_id")
    username: str
    email: EmailStr
    role: UserRole

    class Config:
        from_attributes = True
        populate_by_name = True

# 4. THE MISSING CLASS: Used for the Login Response
class Token(BaseModel):
    access_token: str
    token_type: str
    role: str