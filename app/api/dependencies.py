from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.repositories.admin_repository import AdminRepository


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_admin(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: AsyncSession = Depends(get_db),
):
    try:
        payload = decode_access_token(token)
    except ValueError as exc:
        raise UnauthorizedError("Token invalido o expirado.") from exc

    subject = payload.get("sub")
    if subject is None:
        raise UnauthorizedError("Token invalido o expirado.")

    repository = AdminRepository(db)
    try:
        admin_id = int(subject)
    except (TypeError, ValueError) as exc:
        raise UnauthorizedError("Token invalido o expirado.") from exc

    admin = await repository.get_by_id(admin_id)
    if admin is None:
        raise UnauthorizedError("Admin no autenticado.")
    return admin


async def get_current_active_admin(
    current_admin=Depends(get_current_admin),
):
    if not current_admin.is_active:
        raise ForbiddenError("El admin esta inactivo.")
    return current_admin
