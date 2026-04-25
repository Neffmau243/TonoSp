# Frontend

Base del frontend en `Vue 3 + Vite` para el flujo público del invitado y el panel privado del admin.

## Instalar

```bash
npm install
```

## Ejecutar

```bash
npm run dev
```

## Build

```bash
npm run build
```

## Variables de entorno

Crear un `.env` local en `frontend/` usando como base `.env.example`.

```env
VITE_APP_NAME=CHris Frontend
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

## Estructura actual

- `src/router`: rutas públicas y privadas con guard de autenticación
- `src/layouts`: layout público y layout admin
- `src/views/public`: vista de registro del invitado
- `src/views/auth`: login del admin
- `src/views/admin`: dashboard y listados base
- `src/services`: Axios, auth, eventos, invitados y endpoints públicos
- `src/stores`: sesión del admin con persistencia de token

## Flujo implementado

- `/` busca automáticamente el primer evento público disponible y redirige a su landing
- `/evento/:slug` muestra el evento y permite registrar invitados
- `/evento/:slug/registro/:ticketCode` muestra la confirmación pública del registro
- `/login` permite iniciar sesión como admin
- `/admin`, `/admin/events` y `/admin/guests` quedan protegidas con JWT

Revisar también [BACKEND_CONTRACT.md](C:/Users/Neff_PM/Desktop/CHris/frontend/BACKEND_CONTRACT.md).
