# TripChest

App de retos de viaje para un grupo de amigos: sistema de cofres con puntos, marcador de equipo e individual, y modo aparte de juegos de fiesta. Pensada para reutilizarse en distintos viajes mediante Salas y Partidas.

## Stack

- **Backend**: FastAPI + PostgreSQL + SQLAlchemy (async) + Alembic.
- **Frontend**: Flutter (Android APK + Web/PWA), Riverpod.
- **Despliegue**: Docker Compose, autohospedado en Raspberry Pi 5 detrás de Cloudflare Tunnel.

## Estructura

```
tripchest/
├── backend/    API FastAPI (routers/services/repositories/models/schemas/core)
├── frontend/   App Flutter (feature-based)
├── docker-compose.yml
└── .env.example
```

## Desarrollo local — Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements-dev.txt
cp ../.env.example .env       # OJO: el .env va dentro de backend/, no en la raíz
```

Para el día a día, `dev.ps1` aplica las migraciones y levanta la API de una vez:

```powershell
cd backend
.\dev.ps1
```

O a mano:

```bash
alembic upgrade head
uvicorn app.main:app --reload --port 8010
```

> **Por qué el puerto 8010 y no el 8000**: Docker Desktop suele publicar el 8000 en
> `0.0.0.0` y en IPv6 (`[::1]`). Como uvicorn escucha solo en IPv4, el navegador —que en
> Windows resuelve `localhost` a IPv6 primero— acabaría hablando con Docker en lugar de
> con el backend, y la petición moriría sin respuesta.

Sin `backend/.env`, el backend arranca igualmente con valores por defecto para desarrollo
(SQLite local, secret key de desarrollo, y CORS abierto a cualquier puerto de `localhost`
— solo en `ENVIRONMENT=development`, que es el valor por defecto). En producción,
`CORS_ORIGINS` debe venir siempre explícito en el `.env`.

## Tests — Backend

```bash
cd backend
pytest
```

## Desarrollo local — Frontend

```bash
cd frontend
flutter pub get
flutter run -d chrome
```

Si se omite, `API_BASE_URL` apunta por defecto a `http://127.0.0.1:8010` (el backend
local). Para apuntar a otro sitio:

```bash
flutter run -d chrome --dart-define=API_BASE_URL=http://127.0.0.1:9000
```

## Modo desarrollo (probar sin registrar 4 jugadores)

Probar el juego requiere una sala con 4 jugadores y las dos parejas hechas. Para no
tener que montar eso a mano cada vez:

1. Arranca el backend con `.\dev.ps1` (activa `ENABLE_DEV_TOOLS`).
2. En la app (build de depuración), pulsa **"Modo desarrollo"** en la pantalla de inicio
   o en "Mis salas".
3. Pulsa **"Crear escenario de prueba"**: crea una sala con 4 jugadores, una partida con
   las dos parejas y un catálogo de retos de todas las rarezas.
4. Pulsa cualquiera de los 4 jugadores para entrar como esa persona. Puedes cambiar de
   identidad las veces que quieras — útil para proponer un resultado con uno y
   confirmarlo con otro.

Esto no altera el flujo normal de la app: la ruta `/dev` solo se registra en builds de
depuración, y los endpoints `/dev` del backend están **desactivados por defecto**
(devuelven tokens de autenticación, así que nunca deben estar accesibles en producción).

## Tests — Frontend

```bash
cd frontend
flutter analyze
flutter test
```

`tool/verify_backend_flow.dart` es un script manual (no forma parte de la suite) que
ejercita el flujo de salas contra un backend real en marcha:

```bash
cd frontend
dart run tool/verify_backend_flow.dart
```

## Despliegue

```bash
cp .env.example .env   # y edita los valores reales
docker compose up -d --build
```

El servicio se expone internamente y se enruta mediante Cloudflare Tunnel bajo un subdominio de `ericfolch.com`.

## Estado del proyecto

Ver fases de entrega en el documento de especificación del proyecto.

- Backend: Fases 1-3 completas (base, cofres/retos/resolución, marcadores y desempate).
- Frontend: sistema de theming + feature de Salas (crear/unirse/mis salas) conectada a la API real.
