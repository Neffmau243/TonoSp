from sqlalchemy import Select, select, update

from app.models.background import Background
from app.repositories.base import BaseRepository


class BackgroundRepository(BaseRepository):
    async def list_by_event(self, event_id: int) -> list[Background]:
        stmt: Select[tuple[Background]] = (
            select(Background)
            .where(Background.event_id == event_id)
            .order_by(Background.kind.asc(), Background.created_at.desc(), Background.id.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, background_id: int) -> Background | None:
        return await self.session.get(Background, background_id)

    async def get_active_by_event_id(self, event_id: int, *, kind: str) -> Background | None:
        result = await self.session.execute(
            select(Background).where(
                Background.event_id == event_id,
                Background.kind == kind,
                Background.is_active.is_(True),
            )
        )
        return result.scalar_one_or_none()

    async def create(self, **data: object) -> Background:
        background = Background(**data)
        self.session.add(background)
        return background

    async def update(self, background: Background, **changes: object) -> Background:
        for field, value in changes.items():
            setattr(background, field, value)
        return background

    async def deactivate_by_event(
        self,
        event_id: int,
        *,
        kind: str,
        exclude_background_id: int | None = None,
    ) -> None:
        stmt = update(Background).where(
            Background.event_id == event_id,
            Background.kind == kind,
        )
        if exclude_background_id is not None:
            stmt = stmt.where(Background.id != exclude_background_id)
        stmt = stmt.values(is_active=False)
        await self.session.execute(stmt)

    async def delete(self, background: Background) -> None:
        await self.session.delete(background)
