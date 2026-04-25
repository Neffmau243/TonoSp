# CHris FastAPI Skeleton

Estructura base para comenzar un proyecto con FastAPI.

## Ejecutar

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
uvicorn app.main:app --reload
```

## Migraciones con Alembic

```bash
pip install -e .[dev]
alembic upgrade head
```

Crear una nueva migracion despues de cambiar modelos:

```bash
alembic revision --autogenerate -m "describe tu cambio"
alembic upgrade head
```

## Sembrar datos demo

```bash
python -m app.scripts.seed_demo_data
```

## Auth y fondos

Login admin:

```bash
POST /api/v1/auth/login
```

Rutas publicas:

```bash
GET /api/v1/public/events/{slug}
POST /api/v1/public/events/{slug}/register
```

## Estructura

```text
app/
  api/
  core/
  models/
  repositories/
  schemas/
  services/
alembic/
tests/
```
