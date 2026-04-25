from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.admin_repository import AdminRepository
from app.repositories.event_repository import EventRepository
from app.repositories.guest_repository import GuestRepository
from app.schemas.event import EventCreate, EventUpdate


class EventService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.event_repository = EventRepository(session)
        self.admin_repository = AdminRepository(session)
        self.guest_repository = GuestRepository(session)

    async def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        tipo_evento: str | None = None,
        created_by_admin_id: int | None = None,
        is_public: bool | None = None,
    ):
        return await self.event_repository.list_with_guest_count(
            skip=skip,
            limit=limit,
            tipo_evento=tipo_evento,
            created_by_admin_id=created_by_admin_id,
            is_public=is_public,
        )

    async def get_or_raise(self, event_id: int):
        row = await self.event_repository.get_by_id_with_guest_count(event_id)
        if row is None:
            raise NotFoundError("Evento no encontrado.")
        return row

    async def list_guests(self, event_id: int, *, skip: int = 0, limit: int = 100):
        await self.get_or_raise(event_id)
        return await self.guest_repository.list(skip=skip, limit=limit, event_id=event_id)

    async def create(self, payload: EventCreate, *, created_by_admin_id: int | None = None):
        existing_event = await self.event_repository.get_by_slug(payload.slug)
        if existing_event is not None:
            raise ConflictError("El slug del evento ya existe.")

        await self._ensure_admin_exists(created_by_admin_id)

        event_data = payload.model_dump()
        event_data["created_by_admin_id"] = created_by_admin_id
        event = await self.event_repository.create(**event_data)
        await self._commit_and_refresh(event, "No se pudo crear el evento.")
        created = await self.get_or_raise(event.id)
        return created

    async def update(self, event_id: int, payload: EventUpdate):
        event = await self.event_repository.get_by_id(event_id)
        if event is None:
            raise NotFoundError("Evento no encontrado.")

        update_data = payload.model_dump(exclude_unset=True)
        new_slug = update_data.get("slug")
        if new_slug is not None and new_slug != event.slug:
            existing_event = await self.event_repository.get_by_slug(new_slug)
            if existing_event is not None:
                raise ConflictError("El slug del evento ya existe.")

        await self.event_repository.update(event, **update_data)
        await self._commit_and_refresh(event, "No se pudo actualizar el evento.")
        updated = await self.get_or_raise(event_id)
        return updated

    async def delete(self, event_id: int) -> None:
        event = await self.event_repository.get_by_id(event_id)
        if event is None:
            raise NotFoundError("Evento no encontrado.")

        await self.event_repository.delete(event)
        await self._commit("No se pudo eliminar el evento.")

    async def _ensure_admin_exists(self, admin_id: int | None) -> None:
        if admin_id is None:
            return
        admin = await self.admin_repository.get_by_id(admin_id)
        if admin is None:
            raise NotFoundError("Admin no encontrado.")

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
