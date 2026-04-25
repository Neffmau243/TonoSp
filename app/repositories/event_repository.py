from sqlalchemy import Select, func, select

from app.models.event import Event
from app.models.guest import Guest
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository):
    def _with_guest_count_stmt(self) -> Select[tuple[Event, int]]:
        return (
            select(Event, func.count(Guest.id).label("guest_count"))
            .outerjoin(Guest, Guest.event_id == Event.id)
            .group_by(Event.id)
        )

    async def list_with_guest_count(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        tipo_evento: str | None = None,
        created_by_admin_id: int | None = None,
        is_public: bool | None = None,
    ) -> list[tuple[Event, int]]:
        stmt = self._with_guest_count_stmt().order_by(Event.id.desc())
        if tipo_evento is not None:
            stmt = stmt.where(Event.tipo_evento == tipo_evento)
        if created_by_admin_id is not None:
            stmt = stmt.where(Event.created_by_admin_id == created_by_admin_id)
        if is_public is not None:
            stmt = stmt.where(Event.is_public == is_public)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return [(event, guest_count) for event, guest_count in result.all()]

    async def get_by_id(self, event_id: int) -> Event | None:
        return await self.session.get(Event, event_id)

    async def get_by_id_with_guest_count(self, event_id: int) -> tuple[Event, int] | None:
        result = await self.session.execute(
            self._with_guest_count_stmt().where(Event.id == event_id)
        )
        row = result.one_or_none()
        if row is None:
            return None
        event, guest_count = row
        return event, guest_count

    async def get_by_slug(self, slug: str) -> Event | None:
        result = await self.session.execute(select(Event).where(Event.slug == slug))
        return result.scalar_one_or_none()

    async def get_public_by_slug(self, slug: str) -> Event | None:
        result = await self.session.execute(
            select(Event).where(Event.slug == slug, Event.is_public.is_(True))
        )
        return result.scalar_one_or_none()

    async def list_public(self, *, limit: int = 20) -> list[Event]:
        result = await self.session.execute(
            select(Event)
            .where(Event.is_public.is_(True))
            .order_by(Event.id.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def exists(self, event_id: int) -> bool:
        result = await self.session.execute(select(Event.id).where(Event.id == event_id))
        return result.scalar_one_or_none() is not None

    async def create(self, **data: object) -> Event:
        event = Event(**data)
        self.session.add(event)
        return event

    async def update(self, event: Event, **changes: object) -> Event:
        for field, value in changes.items():
            setattr(event, field, value)
        return event

    async def delete(self, event: Event) -> None:
        await self.session.delete(event)
