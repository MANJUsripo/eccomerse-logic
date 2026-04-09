from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class UserDB(BaseModel):
    username: str
    email: str
    hashed_password: str
    role: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True

    class Config:
        # Allows us to work with MongoDB's ObjectId
        arbitrary_types_allowed = True