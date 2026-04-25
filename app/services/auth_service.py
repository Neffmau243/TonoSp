from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedError
from app.core.security import create_access_token, verify_password
from app.repositories.admin_repository import AdminRepository


class AuthService:
    def __init__(self, session: AsyncSession):
        self.repository = AdminRepository(session)

    async def login(self, username: str, password: str) -> dict:
        admin = await self.repository.get_by_username(username)
        if admin is None or not verify_password(password, admin.password_hash):
            raise UnauthorizedError("Usuario o contraseña incorrectos.")
        if not admin.is_active:
            raise UnauthorizedError("El admin esta inactivo.")

        token = create_access_token(str(admin.id))
        return {
            "access_token": token,
            "token_type": "bearer",
            "admin_id": admin.id,
            "username": admin.username,
        }
