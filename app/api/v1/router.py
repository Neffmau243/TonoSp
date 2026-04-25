from fastapi import APIRouter

from app.api.v1.endpoints.admins import router as admins_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.backgrounds import router as backgrounds_router
from app.api.v1.endpoints.events import router as events_router
from app.api.v1.endpoints.guests import router as guests_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.public import router as public_router


router = APIRouter()
router.include_router(auth_router, prefix="/auth", tags=["auth"])
router.include_router(admins_router, prefix="/admins", tags=["admins"])
router.include_router(backgrounds_router, tags=["backgrounds"])
router.include_router(events_router, prefix="/events", tags=["events"])
router.include_router(guests_router, prefix="/guests", tags=["guests"])
router.include_router(health_router, prefix="/health", tags=["health"])
router.include_router(public_router, prefix="/public", tags=["public"])
