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
cp ../.env.example ../.env    # y edita los valores
alembic upgrade head
uvicorn app.main:app --reload
```

## Tests

```bash
cd backend
pytest
```

## Despliegue

```bash
cp .env.example .env   # y edita los valores reales
docker compose up -d --build
```

El servicio se expone internamente y se enruta mediante Cloudflare Tunnel bajo un subdominio de `ericfolch.com`.

## Estado del proyecto

Ver fases de entrega en el documento de especificación del proyecto. Fase actual: **1 — Base** (modelos, migraciones, autenticación de jugador y admin, salas/partidas).
