from app.core.exceptions import ServiceUnavailableError


def test_healthcheck_returns_ok(client) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_healthcheck_returns_503_when_database_check_fails(client, monkeypatch) -> None:
    async def fail_database_check(session) -> None:
        raise ServiceUnavailableError("Database is unavailable.")

    monkeypatch.setattr(
        "app.api.v1.endpoints.health.check_database_connection",
        fail_database_check,
    )

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database is unavailable."}
