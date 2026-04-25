from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_admin
from app.core.database import get_db
from app.schemas.admin import AdminCreate, AdminRead, AdminUpdate
from app.services.admin_service import AdminService


router = APIRouter(dependencies=[Depends(get_current_active_admin)])


@router.get("", response_model=list[AdminRead])
async def list_admins(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> list[AdminRead]:
    service = AdminService(db)
    return await service.list(skip=skip, limit=limit)


@router.get("/{admin_id}", response_model=AdminRead)
async def get_admin(
    admin_id: int,
    db: AsyncSession = Depends(get_db),
) -> AdminRead:
    service = AdminService(db)
    return await service.get_or_raise(admin_id)


@router.post("", response_model=AdminRead, status_code=status.HTTP_201_CREATED)
async def create_admin(
    payload: AdminCreate,
    db: AsyncSession = Depends(get_db),
) -> AdminRead:
    service = AdminService(db)
    return await service.create(payload)


@router.patch("/{admin_id}", response_model=AdminRead)
async def update_admin(
    admin_id: int,
    payload: AdminUpdate,
    current_admin=Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> AdminRead:
    service = AdminService(db)
    return await service.update(admin_id, payload, current_admin_id=current_admin.id)


@router.delete("/{admin_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_admin(
    admin_id: int,
    current_admin=Depends(get_current_active_admin),
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = AdminService(db)
    await service.delete(admin_id, current_admin_id=current_admin.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
