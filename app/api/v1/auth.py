from fastapi import APIRouter, status
from app.schemas.user_schema import UserCreate, UserResponse, UserLogin, Token
from app.services.auth_service import AuthService

router = APIRouter()

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate):
    return await AuthService.register_user(user_in)

@router.post("/login", response_model=Token)
async def login(user_login: UserLogin):
    return await AuthService.login_user(user_login)