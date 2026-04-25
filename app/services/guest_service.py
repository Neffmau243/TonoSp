from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.event_repository import EventRepository
from app.repositories.guest_repository import GuestRepository
from app.schemas.guest import GuestCreate, GuestUpdate
from app.services.ticket_service import generate_ticket_code


class GuestService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.event_repository = EventRepository(session)
        self.guest_repository = GuestRepository(session)

    async def list(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        event_id: int | None = None,
        tipo_evento: str | None = None,
        dni: str | None = None,
        search: str | None = None,
    ):
        return await self.guest_repository.list(
            skip=skip,
            limit=limit,
            event_id=event_id,
            tipo_evento=tipo_evento,
            dni=dni,
            search=search,
        )

    async def get_or_raise(self, guest_id: int):
        guest = await self.guest_repository.get_by_id(guest_id)
        if guest is None:
            raise NotFoundError("Invitado no encontrado.")
        return guest

    async def create(self, payload: GuestCreate):
        await self._ensure_event_exists(payload.event_id)
        existing_guest = await self.guest_repository.get_by_event_and_dni(payload.event_id, payload.dni)
        if existing_guest is not None:
            raise ConflictError("Ya existe un invitado con ese DNI en el evento.")

        guest_data = payload.model_dump()
        guest_data["ticket_code"] = generate_ticket_code()
        guest = await self.guest_repository.create(**guest_data)
        return await self._commit_and_refresh(
            guest,
            "No se pudo registrar el invitado. Verifica el DNI y el evento.",
        )

    async def update(self, guest_id: int, payload: GuestUpdate):
        guest = await self.get_or_raise(guest_id)
        update_data = payload.model_dump(exclude_unset=True)

        event_id = update_data.get("event_id", guest.event_id)
        dni = update_data.get("dni", guest.dni)
        await self._ensure_event_exists(event_id)

        conflicting_guest = await self.guest_repository.get_by_event_and_dni(event_id, dni)
        if conflicting_guest is not None and conflicting_guest.id != guest.id:
            raise ConflictError("Ya existe un invitado con ese DNI en el evento.")

        await self.guest_repository.update(guest, **update_data)
        return await self._commit_and_refresh(guest, "No se pudo actualizar el invitado.")

    async def delete(self, guest_id: int) -> None:
        guest = await self.get_or_raise(guest_id)
        await self.guest_repository.delete(guest)
        await self._commit("No se pudo eliminar el invitado.")

    async def _ensure_event_exists(self, event_id: int) -> None:
        if not await self.event_repository.exists(event_id):
            raise NotFoundError("El evento no existe.")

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
