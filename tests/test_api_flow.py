from app.services.cloudinary_service import CloudinaryAsset, CloudinaryService


def test_protected_routes_require_auth(client) -> None:
    admin_response = client.get("/api/v1/admins")
    event_response = client.get("/api/v1/events")
    guest_response = client.get("/api/v1/guests")

    assert admin_response.status_code == 401
    assert event_response.status_code == 401
    assert guest_response.status_code == 401


def test_auth_public_flow_and_backgrounds(client, auth_headers, monkeypatch) -> None:
    me_response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert me_response.status_code == 200
    admin_id = me_response.json()["id"]

    event_response = client.post(
        "/api/v1/events",
        headers=auth_headers,
        json={
            "name": "Evento Test",
            "slug": "evento-test",
            "tipo_evento": "boda",
            "description": "Evento para pruebas",
            "fecha_evento": "2026-12-24T20:00:00",
            "ubicacion": "Lima",
            "is_public": True,
        },
    )
    assert event_response.status_code == 201
    event_payload = event_response.json()
    assert event_payload["guest_count"] == 0
    assert event_payload["created_by_admin_id"] == admin_id
    event_id = event_payload["id"]

    hidden_event_response = client.post(
        "/api/v1/events",
        headers=auth_headers,
        json={
            "name": "Evento Oculto",
            "slug": "evento-oculto",
            "tipo_evento": "privado",
            "description": "No debe verse en el home público",
            "fecha_evento": "2026-12-30T20:00:00",
            "ubicacion": "Arequipa",
            "is_public": False,
        },
    )
    assert hidden_event_response.status_code == 201

    spoof_create_response = client.post(
        "/api/v1/events",
        headers=auth_headers,
        json={
            "name": "Evento Spoof",
            "slug": "evento-spoof",
            "tipo_evento": "boda",
            "description": "Intento de spoof",
            "fecha_evento": "2026-12-25T20:00:00",
            "ubicacion": "Cusco",
            "is_public": True,
            "created_by_admin_id": admin_id + 999,
        },
    )
    assert spoof_create_response.status_code == 422

    upload_counter = {"value": 0}

    def fake_upload_image(self, file_obj, *, event_id):
        upload_counter["value"] += 1
        suffix = upload_counter["value"]
        return CloudinaryAsset(
            url=f"https://example.com/backgrounds/{event_id}-{suffix}.png",
            public_id=f"demo/event-{event_id}-{suffix}",
        )

    monkeypatch.setattr(CloudinaryService, "upload_image", fake_upload_image)
    monkeypatch.setattr(CloudinaryService, "delete_image", lambda self, public_id: None)

    background_response = client.post(
        f"/api/v1/events/{event_id}/backgrounds",
        headers=auth_headers,
        data={
            "name": "Fondo principal",
            "kind": "event_banner",
            "is_active": "true",
        },
        files={"file": ("background.png", b"fake-image", "image/png")},
    )
    assert background_response.status_code == 201
    assert background_response.json()["is_active"] is True
    assert background_response.json()["kind"] == "event_banner"

    invitation_background_response = client.post(
        f"/api/v1/events/{event_id}/backgrounds",
        headers=auth_headers,
        data={
            "name": "Invitacion principal",
            "kind": "invitation_banner",
            "is_active": "true",
        },
        files={"file": ("invitation.png", b"fake-image", "image/png")},
    )
    assert invitation_background_response.status_code == 201
    assert invitation_background_response.json()["is_active"] is True
    assert invitation_background_response.json()["kind"] == "invitation_banner"

    public_event_response = client.get("/api/v1/public/events/evento-test")
    assert public_event_response.status_code == 200
    assert public_event_response.json()["background_image_url"] == "https://example.com/backgrounds/1-1.png"
    assert public_event_response.json()["invitation_image_url"] == "https://example.com/backgrounds/1-2.png"

    public_events_response = client.get("/api/v1/public/events")
    assert public_events_response.status_code == 200
    assert len(public_events_response.json()) == 1
    assert public_events_response.json()[0]["slug"] == "evento-test"
    assert public_events_response.json()[0]["invitation_image_url"] == "https://example.com/backgrounds/1-2.png"

    guest_response = client.post(
        "/api/v1/public/events/evento-test/register",
        json={
            "nombre": "Chris",
            "apellido": "Tester",
            "fecha_nacimiento": "1998-01-15",
            "numero": "999888777",
            "genero": "otro",
            "dni": "12345678",
        },
    )
    assert guest_response.status_code == 201
    guest_id = guest_response.json()["id"]

    registration_response = client.get(
        f"/api/v1/public/events/evento-test/registrations/{guest_response.json()['ticket_code']}"
    )
    assert registration_response.status_code == 200
    assert registration_response.json()["event"]["background_image_url"] == "https://example.com/backgrounds/1-1.png"
    assert registration_response.json()["event"]["invitation_image_url"] == "https://example.com/backgrounds/1-2.png"

    registration_by_dni_response = client.get(
        "/api/v1/public/events/evento-test/registrations/by-dni/12345678"
    )
    assert registration_by_dni_response.status_code == 200
    assert registration_by_dni_response.json()["guest"]["ticket_code"] == guest_response.json()["ticket_code"]

    filtered_guests_response = client.get(
        f"/api/v1/guests?event_id={event_id}",
        headers=auth_headers,
    )
    assert filtered_guests_response.status_code == 200
    assert len(filtered_guests_response.json()) == 1

    filtered_by_type_response = client.get(
        "/api/v1/guests?tipo_evento=boda",
        headers=auth_headers,
    )
    assert filtered_by_type_response.status_code == 200
    assert len(filtered_by_type_response.json()) == 1

    search_by_name_response = client.get(
        "/api/v1/guests?search=Chris",
        headers=auth_headers,
    )
    assert search_by_name_response.status_code == 200
    assert len(search_by_name_response.json()) == 1

    update_guest_response = client.patch(
        f"/api/v1/guests/{guest_id}",
        headers=auth_headers,
        json={"apellido": "Editado", "numero": "999111222"},
    )
    assert update_guest_response.status_code == 200
    assert update_guest_response.json()["apellido"] == "Editado"
    assert update_guest_response.json()["numero"] == "999111222"

    event_guests_response = client.get(
        f"/api/v1/events/{event_id}/guests",
        headers=auth_headers,
    )
    assert event_guests_response.status_code == 200
    assert len(event_guests_response.json()) == 1

    updated_event_response = client.get(
        f"/api/v1/events/{event_id}",
        headers=auth_headers,
    )
    assert updated_event_response.status_code == 200
    assert updated_event_response.json()["guest_count"] == 1

    spoof_update_response = client.patch(
        f"/api/v1/events/{event_id}",
        headers=auth_headers,
        json={"created_by_admin_id": admin_id + 999},
    )
    assert spoof_update_response.status_code == 422

    duplicate_guest_response = client.post(
        "/api/v1/public/events/evento-test/register",
        json={
            "nombre": "Chris",
            "apellido": "Duplicado",
            "fecha_nacimiento": "1998-01-15",
            "numero": "999000111",
            "genero": "otro",
            "dni": "12345678",
        },
    )
    assert duplicate_guest_response.status_code == 409

    delete_guest_response = client.delete(f"/api/v1/guests/{guest_id}", headers=auth_headers)
    assert delete_guest_response.status_code == 204
