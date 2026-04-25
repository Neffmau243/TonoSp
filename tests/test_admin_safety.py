import asyncio

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.exceptions import ConflictError
from app.schemas.admin import AdminCreate, AdminUpdate
from app.services.admin_service import AdminService


def test_update_admin_rejects_self_deactivation(client, auth_headers) -> None:
    me_response = client.get("/api/v1/auth/me", headers=auth_headers)
    admin_id = me_response.json()["id"]

    response = client.patch(
        f"/api/v1/admins/{admin_id}",
        headers=auth_headers,
        json={"is_active": False},
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "No puedes desactivar tu propio admin."}


def test_delete_admin_rejects_self_delete(client, auth_headers) -> None:
    me_response = client.get("/api/v1/auth/me", headers=auth_headers)
    admin_id = me_response.json()["id"]

    response = client.delete(f"/api/v1/admins/{admin_id}", headers=auth_headers)

    assert response.status_code == 403
    assert response.json() == {"detail": "No puedes eliminar tu propio admin."}


def test_admin_service_rejects_deactivating_last_active_admin(session_factory) -> None:
    async def scenario() -> None:
        async with session_factory() as session:
            service = AdminService(session)
            active_admin = await service.create(
                AdminCreate(
                    username="solo_activo",
                    password="Admin123*",
                    full_name="Solo Activo",
                    is_active=True,
                )
            )
            await service.create(
                AdminCreate(
                    username="soporte_inactivo",
                    password="Admin123*",
                    full_name="Soporte Inactivo",
                    is_active=False,
                )
            )

            with pytest.raises(ConflictError, match="Debe existir al menos un admin activo."):
                await service.update(
                    active_admin.id,
                    AdminUpdate(is_active=False),
                )

    asyncio.run(scenario())


def test_admin_service_rejects_deleting_last_active_admin(session_factory) -> None:
    async def scenario() -> None:
        async with session_factory() as session:
            service = AdminService(session)
            active_admin = await service.create(
                AdminCreate(
                    username="solo_delete",
                    password="Admin123*",
                    full_name="Solo Delete",
                    is_active=True,
                )
            )
            await service.create(
                AdminCreate(
                    username="delete_inactivo",
                    password="Admin123*",
                    full_name="Delete Inactivo",
                    is_active=False,
                )
            )

            with pytest.raises(ConflictError, match="Debe existir al menos un admin activo."):
                await service.delete(active_admin.id)

    asyncio.run(scenario())


def test_background_reads_do_not_initialize_cloudinary(client, auth_headers, monkeypatch) -> None:
    event_response = client.post(
        "/api/v1/events",
        headers=auth_headers,
        json={
            "name": "Evento sin cloudinary",
            "slug": "evento-sin-cloudinary",
            "tipo_evento": "demo",
            "description": "Lectura de fondos",
            "fecha_evento": "2026-12-24T20:00:00",
            "ubicacion": "Lima",
            "is_public": True,
        },
    )
    assert event_response.status_code == 201
    event_id = event_response.json()["id"]

    def fail_cloudinary_init():
        raise AssertionError("CloudinaryService no debe inicializarse en rutas de lectura.")

    monkeypatch.setattr("app.services.background_service.CloudinaryService", fail_cloudinary_init)

    response = client.get(f"/api/v1/events/{event_id}/backgrounds", headers=auth_headers)

    assert response.status_code == 200
    assert response.json() == []


def test_settings_default_to_debug_false() -> None:
    settings = Settings(_env_file=None, jwt_secret_key="x" * 32)

    assert settings.debug is False


@pytest.mark.parametrize(
    "secret",
    [
        "change-me",
        "change-this-secret-key",
        "short-secret",
        "",
    ],
)
def test_settings_require_secure_jwt_secret(secret: str) -> None:
    with pytest.raises(ValidationError):
        Settings(_env_file=None, jwt_secret_key=secret)
