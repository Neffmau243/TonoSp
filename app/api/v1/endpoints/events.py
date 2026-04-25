from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_admin
from app.core.database import get_db
from app.schemas.event import EventCreate, EventRead, EventUpdate
from app.schemas.guest import GuestRead
from app.services.event_service import EventService


router = APIRouter(dependencies=[Depends(get_current_active_admin)])


@router.get("", response_model=list[EventRead])
async def list_events(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    tipo_evento: str | None = None,
    created_by_admin_id: int | None = None,
    is_public: bool | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[EventRead]:
    service = EventService(db)
    events = await service.list(
        skip=skip,
        limit=limit,
        tipo_evento=tipo_evento,
        created_by_admin_id=created_by_admin_id,
        is_public=is_public,
    )
    return [EventRead.from_model(event, guest_count) for event, guest_count in events]


@router.get("/{event_id}", response_model=EventRead)
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
) -> EventRead:
    service = EventService(db)
    event, guest_count = await service.get_or_raise(event_id)
    return EventRead.from_model(event, guest_count)


@router.get("/{event_id}/guests", response_model=list[GuestRead])
async def list_event_guests(
    event_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[GuestRead]:
    service = EventService(db)
    return await service.list_guests(event_id, skip=skip, limit=limit)


@router.post("", response_model=EventRead, status_code=status.HTTP_201_CREATED)
async def create_event(
    payload: EventCreate,
    current_admin=Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> EventRead:
    service = EventService(db)
    event, guest_count = await service.create(
        payload,
        created_by_admin_id=current_admin.id,
    )
    return EventRead.from_model(event, guest_count)


@router.patch("/{event_id}", response_model=EventRead)
async def update_event(
    event_id: int,
    payload: EventUpdate,
    db: AsyncSession = Depends(get_db),
) -> EventRead:
    service = EventService(db)
    event, guest_count = await service.update(event_id, payload)
    return EventRead.from_model(event, guest_count)


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_event(
    event_id: int,
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = EventService(db)
    await service.delete(event_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
