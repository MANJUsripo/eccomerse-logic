from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from app.core.config import settings

# FIX: We explicitly set the bcrypt 'ident' and handle the library bug
pwd_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__ident="2b" 
)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain password against the hashed version."""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except ValueError:
        # Handles potential legacy hash issues or length errors
        return False

def get_password_hash(password: str) -> str:
    """Hashes the password using bcrypt."""
    return pwd_context.hash(password)

def create_access_token(data: dict):
    """Generates a JWT Access Token."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt