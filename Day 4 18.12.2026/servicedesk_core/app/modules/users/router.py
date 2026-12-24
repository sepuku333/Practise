from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from .schemas import Token, UserCreate, UserRead
from .service import UserService, get_current_user, get_user_service

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post("/register", response_model=UserRead, status_code=201)
async def register_user(data: UserCreate, service: UserService = Depends(get_user_service)):
    return await service.register(data)


@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), service: UserService = Depends(get_user_service)):
    token = await service.authenticate(form_data.username, form_data.password)
    return Token(access_token=token)


@router.get("/me", response_model=UserRead)
async def read_me(current_user: UserRead = Depends(get_current_user)):
    return current_user
