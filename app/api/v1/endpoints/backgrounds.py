from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_admin
from app.core.backgrounds import EVENT_BANNER_KIND
from app.core.database import get_db
from app.schemas.background import BackgroundRead, BackgroundUpdate
from app.services.background_service import BackgroundService


router = APIRouter(dependencies=[Depends(get_current_active_admin)])


@router.get("/events/{event_id}/backgrounds", response_model=list[BackgroundRead])
async def list_backgrounds(
    event_id: int,
    db: AsyncSession = Depends(get_db),
) -> list[BackgroundRead]:
    service = BackgroundService(db)
    return await service.list_by_event(event_id)


@router.get("/backgrounds/{background_id}", response_model=BackgroundRead)
async def get_background(
    background_id: int,
    db: AsyncSession = Depends(get_db),
) -> BackgroundRead:
    service = BackgroundService(db)
    return await service.get_or_raise(background_id)


@router.post(
    "/events/{event_id}/backgrounds",
    response_model=BackgroundRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_background(
    event_id: int,
    current_admin=Depends(get_current_active_admin),
    file: UploadFile = File(...),
    name: Annotated[str, Form(...)] = ...,
    kind: Annotated[str, Form()] = EVENT_BANNER_KIND,
    is_active: Annotated[bool, Form()] = True,
    db: AsyncSession = Depends(get_db),
) -> BackgroundRead:
    service = BackgroundService(db)
    return await service.create(
        event_id=event_id,
        uploaded_by_admin_id=current_admin.id,
        kind=kind,
        name=name,
        is_active=is_active,
        file=file,
    )


@router.patch("/backgrounds/{background_id}", response_model=BackgroundRead)
async def update_background(
    background_id: int,
    payload: BackgroundUpdate,
    db: AsyncSession = Depends(get_db),
) -> BackgroundRead:
    service = BackgroundService(db)
    return await service.update(
        background_id,
        name=payload.name,
        is_active=payload.is_active,
    )


@router.delete("/backgrounds/{background_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_background(
    background_id: int,
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = BackgroundService(db)
    await service.delete(background_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
