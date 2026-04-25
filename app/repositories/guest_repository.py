from sqlalchemy import Select, func, or_, select

from app.models.event import Event
from app.models.guest import Guest
from app.repositories.base import BaseRepository


class GuestRepository(BaseRepository):

    async def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        event_id: int | None = None,
        tipo_evento: str | None = None,
        dni: str | None = None,
        search: str | None = None,
    ) -> list[Guest]:
        stmt: Select[tuple[Guest]] = select(Guest).order_by(Guest.registered_at.desc())
        if event_id is not None:
            stmt = stmt.where(Guest.event_id == event_id)
        if tipo_evento is not None:
            stmt = stmt.join(Event, Guest.event_id == Event.id).where(Event.tipo_evento == tipo_evento)
        if dni is not None:
            stmt = stmt.where(Guest.dni == dni)
        if search is not None and search.strip():
            for term in search.lower().split():
                stmt = stmt.where(
                    or_(
                        func.lower(Guest.nombre).like(f"%{term}%"),
                        func.lower(Guest.apellido).like(f"%{term}%"),
                    )
                )
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, guest_id: int) -> Guest | None:
        return await self.session.get(Guest, guest_id)

    async def get_by_event_and_dni(self, event_id: int, dni: str) -> Guest | None:
        result = await self.session.execute(
            select(Guest).where(Guest.event_id == event_id, Guest.dni == dni)
        )
        return result.scalar_one_or_none()

    async def get_by_ticket_code(self, ticket_code: str) -> Guest | None:
        result = await self.session.execute(select(Guest).where(Guest.ticket_code == ticket_code))
        return result.scalar_one_or_none()

    async def create(self, **data: object) -> Guest:
        guest = Guest(**data)
        self.session.add(guest)
        return guest

    async def update(self, guest: Guest, **changes: object) -> Guest:
        for field, value in changes.items():
            setattr(guest, field, value)
        return guest

    async def delete(self, guest: Guest) -> None:
        await self.session.delete(guest)
