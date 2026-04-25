from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_admin
from app.core.database import get_db
from app.schemas.guest import GuestCreate, GuestRead, GuestUpdate
from app.services.guest_service import GuestService


router = APIRouter(dependencies=[Depends(get_current_active_admin)])


@router.get("", response_model=list[GuestRead])
async def list_guests(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    event_id: int | None = None,
    tipo_evento: str | None = None,
    dni: str | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[GuestRead]:
    service = GuestService(db)
    return await service.list(
        skip=skip,
        limit=limit,
        event_id=event_id,
        tipo_evento=tipo_evento,
        dni=dni,
        search=search,
    )


@router.get("/{guest_id}", response_model=GuestRead)
async def get_guest(
    guest_id: int,
    db: AsyncSession = Depends(get_db),
) -> GuestRead:
    service = GuestService(db)
    return await service.get_or_raise(guest_id)


@router.post("", response_model=GuestRead, status_code=status.HTTP_201_CREATED)
async def create_guest(
    payload: GuestCreate,
    db: AsyncSession = Depends(get_db),
) -> GuestRead:
    service = GuestService(db)
    return await service.create(payload)


@router.patch("/{guest_id}", response_model=GuestRead)
async def update_guest(
    guest_id: int,
    payload: GuestUpdate,
    db: AsyncSession = Depends(get_db),
) -> GuestRead:
    service = GuestService(db)
    return await service.update(guest_id, payload)


@router.delete("/{guest_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_guest(
    guest_id: int,
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = GuestService(db)
    await service.delete(guest_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
