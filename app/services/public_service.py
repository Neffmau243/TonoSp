from app.core.backgrounds import EVENT_BANNER_KIND, INVITATION_BANNER_KIND
from app.core.exceptions import NotFoundError
from app.repositories.background_repository import BackgroundRepository
from app.repositories.event_repository import EventRepository
from app.repositories.guest_repository import GuestRepository
from app.schemas.guest import GuestCreate
from app.schemas.public import PublicEventRead, PublicGuestCreate, PublicRegistrationRead
from app.services.guest_service import GuestService


class PublicService:
    def __init__(self, session):
        self.session = session
        self.event_repository = EventRepository(session)
        self.background_repository = BackgroundRepository(session)
        self.guest_repository = GuestRepository(session)
        self.guest_service = GuestService(session)

    async def get_public_event(self, slug: str):
        event = await self.event_repository.get_public_by_slug(slug)
        if event is None:
            raise NotFoundError("Evento publico no encontrado.")
        event_background = await self.background_repository.get_active_by_event_id(
            event.id,
            kind=EVENT_BANNER_KIND,
        )
        invitation_background = await self.background_repository.get_active_by_event_id(
            event.id,
            kind=INVITATION_BANNER_KIND,
        )
        return event, event_background, invitation_background

    async def list_public_events(self, *, limit: int = 20) -> list[PublicEventRead]:
        events = await self.event_repository.list_public(limit=limit)
        items: list[PublicEventRead] = []

        for event in events:
            event_background = await self.background_repository.get_active_by_event_id(
                event.id,
                kind=EVENT_BANNER_KIND,
            )
            invitation_background = await self.background_repository.get_active_by_event_id(
                event.id,
                kind=INVITATION_BANNER_KIND,
            )
            items.append(
                self._build_public_event_read(
                    event,
                    event_background,
                    invitation_background,
                )
            )

        return items

    async def register_guest(self, slug: str, payload: PublicGuestCreate):
        event, _, _ = await self.get_public_event(slug)
        guest_payload = GuestCreate(
            event_id=event.id,
            nombre=payload.nombre,
            apellido=payload.apellido,
            fecha_nacimiento=payload.fecha_nacimiento,
            numero=payload.numero,
            genero=payload.genero,
            dni=payload.dni,
        )
        return await self.guest_service.create(guest_payload)

    async def get_public_registration(self, slug: str, ticket_code: str) -> PublicRegistrationRead:
        event, event_background, invitation_background = await self.get_public_event(slug)
        guest = await self.guest_repository.get_by_ticket_code(ticket_code)

        if guest is None or guest.event_id != event.id:
            raise NotFoundError("Registro publico no encontrado.")

        return self._build_public_registration_read(
            event,
            event_background,
            invitation_background,
            guest,
        )

    async def get_public_registration_by_dni(self, slug: str, dni: str) -> PublicRegistrationRead:
        event, event_background, invitation_background = await self.get_public_event(slug)
        guest = await self.guest_repository.get_by_event_and_dni(event.id, dni)

        if guest is None:
            raise NotFoundError("Registro publico no encontrado para el DNI ingresado.")

        return self._build_public_registration_read(
            event,
            event_background,
            invitation_background,
            guest,
        )

    def _build_public_event_read(
        self,
        event,
        event_background,
        invitation_background,
    ) -> PublicEventRead:
        return PublicEventRead(
            id=event.id,
            name=event.name,
            slug=event.slug,
            tipo_evento=event.tipo_evento,
            description=event.description,
            fecha_evento=event.fecha_evento,
            ubicacion=event.ubicacion,
            background_image_url=event_background.image_url if event_background else None,
            invitation_image_url=invitation_background.image_url if invitation_background else None,
        )

    def _build_public_registration_read(
        self,
        event,
        event_background,
        invitation_background,
        guest,
    ) -> PublicRegistrationRead:
        return PublicRegistrationRead(
            event=self._build_public_event_read(
                event,
                event_background,
                invitation_background,
            ),
            guest=guest,
        )
