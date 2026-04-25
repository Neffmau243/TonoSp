from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_admin
from app.core.database import get_db
from app.schemas.admin import AdminRead
from app.schemas.auth import LoginResponse
from app.services.auth_service import AuthService


router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db),
) -> LoginResponse:
    service = AuthService(db)
    return await service.login(form_data.username, form_data.password)


@router.get("/me", response_model=AdminRead)
async def me(current_admin=Depends(get_current_active_admin)) -> AdminRead:
    return current_admin
