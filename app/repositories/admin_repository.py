from sqlalchemy import Select, func, select

from app.models.admin import Admin
from app.repositories.base import BaseRepository


class AdminRepository(BaseRepository):

    async def list(self, skip: int = 0, limit: int = 100) -> list[Admin]:
        stmt: Select[tuple[Admin]] = (
            select(Admin)
            .order_by(Admin.id.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, admin_id: int) -> Admin | None:
        return await self.session.get(Admin, admin_id)

    async def get_by_username(self, username: str) -> Admin | None:
        result = await self.session.execute(select(Admin).where(Admin.username == username))
        return result.scalar_one_or_none()

    async def count_active(self) -> int:
        result = await self.session.execute(
            select(func.count(Admin.id)).where(Admin.is_active.is_(True))
        )
        return int(result.scalar_one())

    async def create(
        self,
        *,
        username: str,
        password_hash: str,
        full_name: str | None,
        is_active: bool,
    ) -> Admin:
        admin = Admin(
            username=username,
            password_hash=password_hash,
            full_name=full_name,
            is_active=is_active,
        )
        self.session.add(admin)
        return admin

    async def update(self, admin: Admin, **changes: object) -> Admin:
        for field, value in changes.items():
            setattr(admin, field, value)
        return admin

    async def delete(self, admin: Admin) -> None:
        await self.session.delete(admin)
