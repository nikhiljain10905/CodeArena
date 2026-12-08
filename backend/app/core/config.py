from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=[str(ROOT_DIR / ".env"), str(BACKEND_DIR / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "CodeArena"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "dev-codearena-local-secret-key-change-in-prod"

    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/codearena"
    USE_SQLITE_FALLBACK: bool = True
    SQLITE_DATABASE_URL: str = f"sqlite+aiosqlite:///{(BACKEND_DIR / 'data' / 'codearena.db').as_posix()}"

    REDIS_URL: str = "redis://localhost:6379/0"
    USE_INMEMORY_REDIS_FALLBACK: bool = True

    CODEFORCES_API_BASE: str = "https://codeforces.com/api"
    CODEFORCES_API_KEY: str = ""
    CODEFORCES_API_SECRET: str = ""
    CODEFORCES_RATE_LIMIT_SECONDS: float = 2.1
    PROBLEMSET_CACHE_TTL_SECONDS: int = 86400

    DOWNLOAD_DIR: str = str(BACKEND_DIR / "data" / "downloads")
    ML_ARTIFACT_DIR: str = str(BACKEND_DIR / "ml" / "artifacts")
    ML_MODEL_PATH: str = str(BACKEND_DIR / "ml" / "artifacts" / "solve_prob_lgbm.pkl")

    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    ICPC_DURATION_MINUTES: int = 90
    ICPC_WRONG_PENALTY_MINUTES: int = 20
    VERIFICATION_TIMEOUT_SECONDS: int = 60

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    Path(settings.DOWNLOAD_DIR).mkdir(parents=True, exist_ok=True)
    Path(settings.ML_ARTIFACT_DIR).mkdir(parents=True, exist_ok=True)
    (BACKEND_DIR / "data").mkdir(parents=True, exist_ok=True)
    return settings
