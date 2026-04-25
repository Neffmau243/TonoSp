import asyncio

from app.core.database import AsyncSessionLocal
from app.repositories.admin_repository import AdminRepository
from app.repositories.event_repository import EventRepository
from app.repositories.guest_repository import GuestRepository
from app.schemas.admin import AdminCreate
from app.schemas.event import EventCreate
from app.schemas.guest import GuestCreate
from app.services.admin_service import AdminService
from app.services.event_service import EventService
from app.services.guest_service import GuestService


async def seed() -> None:
    if AsyncSessionLocal is None:
        raise RuntimeError("DATABASE_URL is not configured.")

    async with AsyncSessionLocal() as session:
        admin_repository = AdminRepository(session)
        event_repository = EventRepository(session)
        guest_repository = GuestRepository(session)

        admin = await admin_repository.get_by_username("admin_demo")
        if admin is None:
            admin = await AdminService(session).create(
                AdminCreate(
                    username="admin_demo",
                    password="Admin123*",
                    full_name="Administrador Demo",
                    is_active=True,
                )
            )

        events_to_seed = [
            EventCreate(
                name="Boda Demo",
                slug="boda-demo-2026",
                tipo_evento="boda",
                description="Evento demo para pruebas funcionales.",
                fecha_evento="2026-10-10T18:00:00",
                ubicacion="Lima",
                is_public=True,
            ),
            EventCreate(
                name="Conferencia Demo",
                slug="conferencia-demo-2026",
                tipo_evento="conferencia",
                description="Segundo evento demo para filtros y listados.",
                fecha_evento="2026-11-15T09:00:00",
                ubicacion="Arequipa",
                is_public=True,
            ),
        ]

        created_events = []
        event_service = EventService(session)
        guest_service = GuestService(session)
        for event_payload in events_to_seed:
            existing_event = await event_repository.get_by_slug(event_payload.slug)
            if existing_event is None:
                existing_event, _ = await event_service.create(
                    event_payload,
                    created_by_admin_id=admin.id,
                )
            created_events.append(existing_event)

        guests_to_seed = [
            GuestCreate(
                event_id=created_events[0].id,
                nombre="Lucia",
                apellido="Garcia",
                fecha_nacimiento="1997-04-12",
                numero="987111222",
                genero="femenino",
                dni="70000001",
            ),
            GuestCreate(
                event_id=created_events[0].id,
                nombre="Marco",
                apellido="Perez",
                fecha_nacimiento="1994-09-01",
                numero="987333444",
                genero="masculino",
                dni="70000002",
            ),
            GuestCreate(
                event_id=created_events[1].id,
                nombre="Sofia",
                apellido="Ruiz",
                fecha_nacimiento="1999-02-20",
                numero="987555666",
                genero="femenino",
                dni="70000003",
            ),
        ]

        for guest_payload in guests_to_seed:
            existing_guest = await guest_repository.get_by_event_and_dni(
                guest_payload.event_id,
                guest_payload.dni,
            )
            if existing_guest is None:
                await guest_service.create(guest_payload)

        remaining_admins = await admin_repository.list()
        print(f"admins={len(remaining_admins)}")
        print(f"seed_admin_username={admin.username}")
        print("seed_admin_password=Admin123*")
        for event in created_events:
            event_row = await event_repository.get_by_id_with_guest_count(event.id)
            if event_row is None:
                continue
            loaded_event, guest_count = event_row
            print(
                f"event={loaded_event.id}|{loaded_event.name}|{loaded_event.tipo_evento}|guests={guest_count}"
            )


if __name__ == "__main__":
    asyncio.run(seed())
