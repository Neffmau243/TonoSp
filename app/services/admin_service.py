from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.core.security import hash_password
from app.repositories.admin_repository import AdminRepository
from app.schemas.admin import AdminCreate, AdminUpdate


class AdminService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = AdminRepository(session)

    async def list(self, skip: int = 0, limit: int = 100):
        return await self.repository.list(skip=skip, limit=limit)

    async def get_or_raise(self, admin_id: int):
        admin = await self.repository.get_by_id(admin_id)
        if admin is None:
            raise NotFoundError("Admin no encontrado.")
        return admin

    async def create(self, payload: AdminCreate):
        existing_admin = await self.repository.get_by_username(payload.username)
        if existing_admin is not None:
            raise ConflictError("El username ya existe.")

        admin = await self.repository.create(
            username=payload.username,
            password_hash=hash_password(payload.password),
            full_name=payload.full_name,
            is_active=payload.is_active,
        )
        return await self._commit_and_refresh(admin, "No se pudo crear el admin.")

    async def update(
        self,
        admin_id: int,
        payload: AdminUpdate,
        *,
        current_admin_id: int | None = None,
    ):
        admin = await self.get_or_raise(admin_id)
        update_data = payload.model_dump(exclude_unset=True)

        password = update_data.pop("password", None)
        if password:
            update_data["password_hash"] = hash_password(password)

        if update_data.get("is_active") is False:
            await self._ensure_can_deactivate(admin, current_admin_id=current_admin_id)

        new_username = update_data.get("username")
        if new_username is not None and new_username != admin.username:
            existing_admin = await self.repository.get_by_username(new_username)
            if existing_admin is not None:
                raise ConflictError("El username ya existe.")

        await self.repository.update(admin, **update_data)
        return await self._commit_and_refresh(admin, "No se pudo actualizar el admin.")

    async def delete(self, admin_id: int, *, current_admin_id: int | None = None) -> None:
        admin = await self.get_or_raise(admin_id)
        await self._ensure_can_delete(admin, current_admin_id=current_admin_id)
        await self.repository.delete(admin)
        await self._commit("No se pudo eliminar el admin.")

    async def _ensure_can_deactivate(self, admin, *, current_admin_id: int | None) -> None:
        if not admin.is_active:
            return
        if current_admin_id is not None and admin.id == current_admin_id:
            raise ForbiddenError("No puedes desactivar tu propio admin.")
        if await self.repository.count_active() <= 1:
            raise ConflictError("Debe existir al menos un admin activo.")

    async def _ensure_can_delete(self, admin, *, current_admin_id: int | None) -> None:
        if current_admin_id is not None and admin.id == current_admin_id:
            raise ForbiddenError("No puedes eliminar tu propio admin.")
        if admin.is_active and await self.repository.count_active() <= 1:
            raise ConflictError("Debe existir al menos un admin activo.")

    async def _commit(self, error_message: str) -> None:
        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError(error_message) from exc

    async def _commit_and_refresh(self, instance, error_message: str):
        await self._commit(error_message)
        await self.session.refresh(instance)
        return instance
