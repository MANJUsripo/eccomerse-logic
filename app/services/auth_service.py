import logging
from fastapi import HTTPException, status
from app.repositories.user_repo import UserRepository
from app.core.security import get_password_hash, verify_password, create_access_token
from app.schemas.user_schema import UserCreate, UserLogin

# 🎯 Configure the logger for this specific module
logger = logging.getLogger(__name__)

class AuthService:
    @staticmethod
    async def register_user(user_in: UserCreate):
        logger.info(f"Registration attempt for email: {user_in.email}")
        
        # 1. Check if user already exists in DB
        existing_user = await UserRepository.get_by_email(user_in.email)
        if existing_user:
            logger.warning(f"Registration failed: Email {user_in.email} already exists.")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Email already registered"
            )
        
        # 2. Prepare data
        user_dict = user_in.model_dump()
        user_dict["hashed_password"] = get_password_hash(user_dict.pop("password"))
        
        # 3. Save to MongoDB
        new_user = await UserRepository.create(user_dict)
        logger.info(f"User successfully registered: {user_in.email}")
        return new_user

    @staticmethod
    async def login_user(user_login: UserLogin):
        logger.info(f"Login attempt: {user_login.email}")
        
        # 1. Find user by email
        user = await UserRepository.get_by_email(user_login.email)
        
        # 2. Verify existence and password match
        if not user or not verify_password(user_login.password, user["hashed_password"]):
            logger.error(f"Login failed: Invalid credentials for {user_login.email}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, 
                detail="Invalid email or password"
            )
        
        # 3. Generate JWT Token
        token_data = {"sub": user["email"], "role": user["role"]}
        token = create_access_token(data=token_data)
        
        logger.info(f"Login successful: {user_login.email} (Role: {user['role']})")
        return {
            "access_token": token, 
            "token_type": "bearer", 
            "role": user["role"]
        }