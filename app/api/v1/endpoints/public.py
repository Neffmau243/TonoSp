from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.guest import GuestRead
from app.schemas.public import PublicEventRead, PublicGuestCreate, PublicRegistrationRead
from app.services.public_service import PublicService


router = APIRouter()


@router.get("/events", response_model=list[PublicEventRead])
async def list_public_events(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
) -> list[PublicEventRead]:
    service = PublicService(db)
    return await service.list_public_events(limit=limit)


@router.get("/events/{slug}", response_model=PublicEventRead)
async def get_public_event(
    slug: str,
    db: AsyncSession = Depends(get_db),
) -> PublicEventRead:
    service = PublicService(db)
    event, event_background, invitation_background = await service.get_public_event(slug)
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


@router.post("/events/{slug}/register", response_model=GuestRead, status_code=status.HTTP_201_CREATED)
async def register_public_guest(
    slug: str,
    payload: PublicGuestCreate,
    db: AsyncSession = Depends(get_db),
) -> GuestRead:
    service = PublicService(db)
    return await service.register_guest(slug, payload)


@router.get("/events/{slug}/registrations/by-dni/{dni}", response_model=PublicRegistrationRead)
async def get_public_registration_by_dni(
    slug: str,
    dni: str,
    db: AsyncSession = Depends(get_db),
) -> PublicRegistrationRead:
    service = PublicService(db)
    return await service.get_public_registration_by_dni(slug, dni)


@router.get("/events/{slug}/registrations/{ticket_code}", response_model=PublicRegistrationRead)
async def get_public_registration(
    slug: str,
    ticket_code: str,
    db: AsyncSession = Depends(get_db),
) -> PublicRegistrationRead:
    service = PublicService(db)
    return await service.get_public_registration(slug, ticket_code)
