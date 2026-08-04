import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import get_settings
from app.core.error_handlers import register_exception_handlers
from app.core.rate_limit import limiter
from app.routers import challenge_instances, challenges, chests, games, rooms, tiebreak_chests

settings = get_settings()

logging.basicConfig(level=settings.log_level)

app = FastAPI(title="TripChest API", version="0.1.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rooms.router)
app.include_router(games.router)
app.include_router(challenges.router)
app.include_router(chests.router)
app.include_router(challenge_instances.router)
app.include_router(tiebreak_chests.router)


@app.get("/health", tags=["meta"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
