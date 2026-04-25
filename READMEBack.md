# README Backend

## Resumen

Este backend fue construido con `FastAPI`, `SQLAlchemy 2.x`, `Alembic`, `MySQL`, `JWT` y `Cloudinary`.

Actualmente cubre estos módulos:

- autenticación de admin con JWT
- CRUD de admins
- CRUD de eventos
- CRUD de invitados
- CRUD de fondos por evento con Cloudinary
- endpoints públicos para ver un evento por `slug` y registrar invitados
- migraciones con Alembic
- datos demo para pruebas locales
- pruebas automáticas básicas del flujo principal

## Qué se implementó

### 1. Base del proyecto

Se dejó una estructura backend separada por capas:

```text
app/
  api/
    v1/
      endpoints/
  core/
  models/
  repositories/
  schemas/
  services/
alembic/
tests/
```

La idea es mantener responsabilidades claras:

- `models`: definición de tablas SQLAlchemy
- `schemas`: contratos de entrada/salida con Pydantic
- `repositories`: acceso a datos
- `services`: lógica de negocio
- `api/endpoints`: rutas HTTP
- `core`: configuración, seguridad, base de datos y excepciones

### 2. Modelos y base de datos

Se definieron estas tablas:

- `admins`
- `events`
- `guests`
- `backgrounds`

Relaciones principales:

- un `admin` puede crear varios `events`
- un `event` puede tener varios `guests`
- un `event` puede tener varios `backgrounds`
- un `background` puede ser activado como fondo actual del evento

### 3. Autenticación

Se implementó login con JWT para el panel admin:

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

Las rutas administrativas quedaron protegidas con Bearer token:

- `admins`
- `events`
- `guests`
- `backgrounds`

### 4. Flujo público

Se separó el flujo del invitado del flujo administrativo.

Rutas públicas:

- `GET /api/v1/public/events/{slug}`
- `POST /api/v1/public/events/{slug}/register`

Esto permite:

- mostrar la información pública del evento
- cargar el fondo activo del evento
- registrar invitados sin exponer rutas administrativas

### 5. Fondos con Cloudinary

Se implementó el CRUD de fondos por evento:

- listar fondos de un evento
- subir fondo a Cloudinary
- marcar fondo como activo
- actualizar nombre/estado
- eliminar fondo

Ruta clave de subida:

- `POST /api/v1/events/{event_id}/backgrounds`

La subida usa `multipart/form-data`.

### 6. Mejoras de mantenibilidad

Se corrigieron varias cosas para que el proyecto escale mejor:

- la lógica repetida de endpoints fue movida a `services`
- los `repositories` ya no hacen `commit` por su cuenta
- el rollback se maneja de forma más segura en la sesión
- `guest_count` de eventos se calcula con agregación SQL, no cargando todos los invitados
- se centralizó el manejo de errores de dominio
- los schemas rechazan campos extra
- se corrigió la instalación editable con `pip install -e .[dev]`

## Rutas principales

### Auth

- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

### Admins

- `GET /api/v1/admins`
- `POST /api/v1/admins`
- `GET /api/v1/admins/{admin_id}`
- `PATCH /api/v1/admins/{admin_id}`
- `DELETE /api/v1/admins/{admin_id}`

### Events

- `GET /api/v1/events`
- `POST /api/v1/events`
- `GET /api/v1/events/{event_id}`
- `PATCH /api/v1/events/{event_id}`
- `DELETE /api/v1/events/{event_id}`
- `GET /api/v1/events/{event_id}/guests`

### Guests

- `GET /api/v1/guests`
- `POST /api/v1/guests`
- `GET /api/v1/guests/{guest_id}`
- `PATCH /api/v1/guests/{guest_id}`
- `DELETE /api/v1/guests/{guest_id}`

Filtros soportados:

- `event_id`
- `tipo_evento`
- `dni`

### Backgrounds

- `GET /api/v1/events/{event_id}/backgrounds`
- `POST /api/v1/events/{event_id}/backgrounds`
- `GET /api/v1/backgrounds/{background_id}`
- `PATCH /api/v1/backgrounds/{background_id}`
- `DELETE /api/v1/backgrounds/{background_id}`

### Público

- `GET /api/v1/public/events/{slug}`
- `POST /api/v1/public/events/{slug}/register`

### Utilidad

- `GET /`
- `GET /api/v1/health`
- `GET /docs`
- `GET /openapi.json`

## Variables de entorno

Archivo base: [.env.example](C:/Users/Neff_PM/Desktop/CHris/.env.example)

Variables importantes:

```env
APP_NAME=CHris API
APP_VERSION=0.1.0
DEBUG=true
API_V1_STR=/api/v1

DATABASE_URL=mysql+asyncmy://root:password@localhost:3306/chris_db
DB_ECHO=false

JWT_SECRET_KEY=change-this-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
CLOUDINARY_FOLDER=chris
```

## Comandos importantes

### 1. Crear entorno virtual

```powershell
python -m venv .venv
```

### 2. Activar entorno virtual

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```powershell
pip install -e .[dev]
```

### 4. Aplicar migraciones

```powershell
alembic upgrade head
```

### 5. Ver migración actual

```powershell
alembic current
```

### 6. Crear nueva migración

Usar esto solo después de modificar modelos:

```powershell
alembic revision --autogenerate -m "describe tu cambio"
alembic upgrade head
```

### 7. Levantar el servidor

```powershell
uvicorn app.main:app --reload
```

### 8. Abrir Swagger

```text
http://127.0.0.1:8000/docs
```

### 9. Sembrar datos demo

```powershell
python -m app.scripts.seed_demo_data
```

### 10. Correr tests

```powershell
pytest -q
```

## Flujo recomendado de trabajo

### Si la base ya existe

```powershell
.venv\Scripts\Activate.ps1
pip install -e .[dev]
alembic upgrade head
uvicorn app.main:app --reload
```

### Si cambias modelos

```powershell
alembic revision --autogenerate -m "nuevo cambio"
alembic upgrade head
pytest -q
```

## Datos demo

El script de seed deja datos de prueba persistentes en la base local.

Admin demo:

- usuario: `admin_demo`
- contraseña: `Admin123*`

Ese usuario sirve para:

- hacer login
- probar endpoints protegidos
- subir fondos
- crear eventos
- probar Swagger con `Authorize`

## Archivos importantes

- [app/main.py](C:/Users/Neff_PM/Desktop/CHris/app/main.py)
- [app/core/config.py](C:/Users/Neff_PM/Desktop/CHris/app/core/config.py)
- [app/core/database.py](C:/Users/Neff_PM/Desktop/CHris/app/core/database.py)
- [app/core/security.py](C:/Users/Neff_PM/Desktop/CHris/app/core/security.py)
- [app/api/dependencies.py](C:/Users/Neff_PM/Desktop/CHris/app/api/dependencies.py)
- [app/api/v1/router.py](C:/Users/Neff_PM/Desktop/CHris/app/api/v1/router.py)
- [alembic/versions/20260423_0001_initial_schema.py](C:/Users/Neff_PM/Desktop/CHris/alembic/versions/20260423_0001_initial_schema.py)

## Estado actual

El backend ya tiene una base sólida para continuar con:

- frontend admin
- frontend público de registro
- generación de entradas con Pillow
- exportaciones de invitados
- dashboard del admin

## Dónde crear el frontend

Recomendación para este proyecto:

Crear el frontend **dentro del mismo repositorio**, pero **fuera de `app/`**.

La estructura recomendada sería:

```text
CHris/
  app/        # backend FastAPI
  frontend/   # frontend Vue
  alembic/
  tests/
```

### Por qué así

- backend y frontend quedan versionados juntos
- es más fácil compartir `.env.example`, documentación y flujo de desarrollo
- puedes manejar el proyecto como un monorepo simple
- no mezclas código Vue dentro del backend Python
- después será más fácil conectar rutas, CORS, despliegue y documentación

### Qué no recomiendo

- no poner el frontend dentro de `app/`
- no sacarlo a otro repositorio todavía

Para tu caso actual, lo mejor es:

- `frontend/` en la raíz del proyecto
- backend en `app/`
- un solo repo por ahora
