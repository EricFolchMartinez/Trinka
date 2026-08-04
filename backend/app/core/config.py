from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "sqlite+aiosqlite:///./tripchest.db"
    secret_key: str = "insecure-dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    player_token_expire_days: int = 365
    admin_token_expire_hours: int = 12

    cors_origins: str = ""
    trust_cloudflare_headers: bool = False

    # Endpoints de /dev, que crean escenarios de prueba y devuelven tokens de jugador
    # ya emitidos. Por defecto DESACTIVADO: así un despliegue al que se le olvide fijar
    # ENVIRONMENT nunca puede acabar repartiendo credenciales. Hay que activarlo
    # explícitamente en local (lo hace `dev.ps1`).
    enable_dev_tools: bool = False

    environment: str = "development"
    log_level: str = "INFO"

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
