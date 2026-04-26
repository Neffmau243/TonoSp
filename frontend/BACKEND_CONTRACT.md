# Backend Contract

## Objetivo

Este documento resume el contrato que el frontend espera consumir del backend FastAPI.

La base URL debe venir desde:

```env
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Formato general de respuestas

### Respuesta exitosa

El backend responde JSON.

Ejemplo:

```json
{
  "status": "ok"
}
```

### Respuesta con error

El backend responde con este formato:

```json
{
  "detail": "Mensaje de error"
}
```

## Autenticación

### Login de admin

`POST /auth/login`

Tipo de contenido:

`application/x-www-form-urlencoded`

Body esperado:

```text
username=admin_demo
password=Admin123*
```

Respuesta:

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer",
  "admin_id": 2,
  "username": "admin_demo"
}
```

### Admin autenticado

`GET /auth/me`

Header requerido:

```text
Authorization: Bearer <token>
```

Respuesta:

```json
{
  "id": 2,
  "username": "admin_demo",
  "full_name": "Administrador Demo",
  "is_active": true,
  "created_at": "2026-04-23T00:00:00",
  "updated_at": "2026-04-23T00:00:00"
}
```

## Eventos públicos

### Listar eventos públicos disponibles

`GET /public/events`

Ejemplo:

`GET /public/events?limit=1`

Respuesta:

```json
[
  {
    "id": 2,
    "name": "Boda Demo",
    "slug": "boda-demo-2026",
    "tipo_evento": "boda",
    "description": "Evento demo para pruebas funcionales.",
    "fecha_evento": "2026-10-10T18:00:00",
    "ubicacion": "Lima",
    "background_image_url": "https://..."
  }
]
```

### Obtener evento por slug

`GET /public/events/{slug}`

Ejemplo:

`GET /public/events/boda-demo-2026`

Respuesta:

```json
{
  "id": 2,
  "name": "Boda Demo",
  "slug": "boda-demo-2026",
  "tipo_evento": "boda",
  "description": "Evento demo para pruebas funcionales.",
  "fecha_evento": "2026-10-10T18:00:00",
  "ubicacion": "Lima",
  "background_image_url": "https://..."
}
```

### Registro público de invitado

`POST /public/events/{slug}/register`

Body esperado:

```json
{
  "nombre": "Lucia",
  "apellido": "Garcia",
  "fecha_nacimiento": "1997-04-12",
  "numero": "987111222",
  "genero": "femenino",
  "dni": "70000001"
}
```

Respuesta:

```json
{
  "id": 2,
  "event_id": 2,
  "nombre": "Lucia",
  "apellido": "Garcia",
  "fecha_nacimiento": "1997-04-12",
  "numero": "987111222",
  "genero": "femenino",
  "dni": "70000001",
  "ticket_code": "....",
  "ticket_url": null,
  "registered_at": "2026-04-23T00:00:00"
}
```

### Confirmación pública del registro

`GET /public/events/{slug}/registrations/{ticket_code}`

Respuesta:

```json
{
  "event": {
    "id": 2,
    "name": "Boda Demo",
    "slug": "boda-demo-2026",
    "tipo_evento": "boda",
    "description": "Evento demo para pruebas funcionales.",
    "fecha_evento": "2026-10-10T18:00:00",
    "ubicacion": "Lima",
    "background_image_url": "https://..."
  },
  "guest": {
    "id": 2,
    "event_id": 2,
    "nombre": "Lucia",
    "apellido": "Garcia",
    "fecha_nacimiento": "1997-04-12",
    "numero": "987111222",
    "genero": "femenino",
    "dni": "70000001",
    "ticket_code": "....",
    "ticket_url": null,
    "registered_at": "2026-04-23T00:00:00"
  }
}
```

### Buscar registro público por DNI

`GET /public/events/{slug}/registrations/by-dni/{dni}`

Devuelve la misma estructura de la confirmación pública para que el frontend pueda recuperar la entrada y redirigir a `/evento/:slug/registro/:ticketCode`.

## Rutas administrativas protegidas

Todas estas rutas requieren:

```text
Authorization: Bearer <token>
```

### Admins

- `GET /admins`
- `POST /admins`
- `GET /admins/{admin_id}`
- `PATCH /admins/{admin_id}`
- `DELETE /admins/{admin_id}`

### Events

- `GET /events`
- `POST /events`
- `GET /events/{event_id}`
- `PATCH /events/{event_id}`
- `DELETE /events/{event_id}`
- `GET /events/{event_id}/guests`

### Guests

- `GET /guests`
- `POST /guests`
- `GET /guests/{guest_id}`
- `PATCH /guests/{guest_id}`
- `DELETE /guests/{guest_id}`

Filtros soportados en `GET /guests`:

- `event_id`
- `tipo_evento`
- `dni`

### Backgrounds

- `GET /events/{event_id}/backgrounds`
- `POST /events/{event_id}/backgrounds`
- `GET /backgrounds/{background_id}`
- `PATCH /backgrounds/{background_id}`
- `DELETE /backgrounds/{background_id}`

## Formatos importantes del frontend

### Crear fondo

`POST /events/{event_id}/backgrounds`

Debe enviarse como `multipart/form-data`.

Campos:

- `file`: archivo imagen
- `name`: nombre del fondo
- `is_active`: `true` o `false`

### Crear o actualizar recursos JSON

Para `admins`, `events` y `guests` administrativos usar:

```text
Content-Type: application/json
```

## Convenciones recomendadas para el frontend

- guardar el JWT en memoria o en almacenamiento controlado por el flujo del proyecto
- enviar siempre `Authorization: Bearer <token>` en rutas protegidas
- tomar `detail` como mensaje estándar de error
- usar `slug` para la experiencia pública del invitado
- usar `event_id` para panel admin y relaciones internas

## Rutas esperadas por el frontend

- `/` resuelve automáticamente el primer evento público disponible
- `/evento/:slug` consume el flujo público del invitado
- `/evento/:slug/buscar-entrada` permite recuperar la entrada con DNI
- `/evento/:slug/registro/:ticketCode` consume la pantalla pública de confirmación
- `/login` usa el login del admin
- `/admin`, `/admin/events` y `/admin/guests` requieren JWT válido
