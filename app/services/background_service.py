from fastapi import UploadFile
from fastapi.concurrency import run_in_threadpool
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.backgrounds import BACKGROUND_KINDS, EVENT_BANNER_KIND
from app.core.exceptions import ConflictError, NotFoundError
from app.repositories.background_repository import BackgroundRepository
from app.repositories.event_repository import EventRepository
from app.services.cloudinary_service import CloudinaryService


class BackgroundService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = BackgroundRepository(session)
        self.event_repository = EventRepository(session)
        self.cloudinary_service: CloudinaryService | None = None

    async def list_by_event(self, event_id: int):
        await self._ensure_event_exists(event_id)
        return await self.repository.list_by_event(event_id)

    async def get_or_raise(self, background_id: int):
        background = await self.repository.get_by_id(background_id)
        if background is None:
            raise NotFoundError("Fondo no encontrado.")
        return background

    async def get_active_for_event(self, event_id: int):
        return await self.repository.get_active_by_event_id(event_id, kind=EVENT_BANNER_KIND)

    async def create(
        self,
        *,
        event_id: int,
        uploaded_by_admin_id: int,
        kind: str,
        name: str,
        is_active: bool,
        file: UploadFile,
    ):
        await self._ensure_event_exists(event_id)
        self._validate_kind(kind)
        if not file.content_type or not file.content_type.startswith("image/"):
            raise ConflictError("El archivo debe ser una imagen.")

        cloudinary_service = self._get_cloudinary_service()
        await file.seek(0)
        uploaded_asset = await run_in_threadpool(
            cloudinary_service.upload_image,
            file.file,
            event_id=event_id,
        )

        try:
            if is_active:
                await self.repository.deactivate_by_event(event_id, kind=kind)
            background = await self.repository.create(
                event_id=event_id,
                uploaded_by_admin_id=uploaded_by_admin_id,
                kind=kind,
                name=name,
                image_url=uploaded_asset.url,
                cloudinary_public_id=uploaded_asset.public_id,
                is_active=is_active,
            )
            await self._commit_and_refresh(background, "No se pudo crear el fondo.")
            return background
        except Exception:
            await run_in_threadpool(cloudinary_service.delete_image, uploaded_asset.public_id)
            raise

    async def update(self, background_id: int, *, name: str | None, is_active: bool | None):
        background = await self.get_or_raise(background_id)

        changes: dict[str, object] = {}
        if name is not None:
            changes["name"] = name
        if is_active is not None:
            changes["is_active"] = is_active
            if is_active:
                await self.repository.deactivate_by_event(
                    background.event_id,
                    kind=background.kind,
                    exclude_background_id=background.id,
                )

        await self.repository.update(background, **changes)
        return await self._commit_and_refresh(background, "No se pudo actualizar el fondo.")

    async def delete(self, background_id: int) -> None:
        background = await self.get_or_raise(background_id)
        public_id = background.cloudinary_public_id
        await self.repository.delete(background)
        await self._commit("No se pudo eliminar el fondo.")
        try:
            cloudinary_service = self._get_cloudinary_service()
            await run_in_threadpool(cloudinary_service.delete_image, public_id)
        except Exception:
            pass

    def _get_cloudinary_service(self) -> CloudinaryService:
        if self.cloudinary_service is None:
            self.cloudinary_service = CloudinaryService()
        return self.cloudinary_service

    def _validate_kind(self, kind: str) -> None:
        if kind not in BACKGROUND_KINDS:
            raise ConflictError("El tipo de fondo no es valido.")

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
