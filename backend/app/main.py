import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.error_handlers import register_exception_handlers
from app.core.rate_limit import limiter
from app.routers import challenge_instances, challenges, chests, dev, games, rooms, tiebreak_chests

settings = get_settings()

logging.basicConfig(level=settings.log_level)

app = FastAPI(title="TripChest API", version="0.1.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
register_exception_handlers(app)

_cors_origins = settings.cors_origins_list
# En desarrollo local, sin CORS_ORIGINS configurado (p. ej. ejecutando uvicorn sin un
# backend/.env), no bloqueamos con una lista vacía: permitimos cualquier puerto de
# localhost, que es lo que usan `flutter run -d chrome` y `flutter build web` sirviendo
# en local. En producción CORS_ORIGINS siempre debe venir explícito en el .env.
_cors_kwargs = (
    {"allow_origin_regex": r"http://(localhost|127\.0\.0\.1)(:\d+)?"}
    if settings.environment == "development" and not _cors_origins
    else {"allow_origins": _cors_origins}
)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    **_cors_kwargs,
)

app.include_router(rooms.router)
app.include_router(games.router)
app.include_router(challenges.router)
app.include_router(chests.router)
app.include_router(challenge_instances.router)
app.include_router(tiebreak_chests.router)
app.include_router(dev.router)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
