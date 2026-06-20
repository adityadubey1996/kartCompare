"""App configuration loaded from environment variables."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Steel Browser CDP endpoint — KartCompare's dedicated Steel instance
    # (docker-compose `steel` service) exposes its CDP redirect port here.
    cdp_url: str = "http://127.0.0.1:9423"

    # FastAPI server
    host: str = "0.0.0.0"
    port: int = 8000

    # Max concurrent scraper semaphore slots (shared across all active jobs)
    scraper_concurrency: int = 6

    # Max jobs to hold in the queue before rejecting new ones
    queue_max_size: int = 50

    # Number of background worker tasks
    worker_count: int = 2

    cors_origins: list[str] = ["*"]

    # --------------------------------------------------------------------- #
    # Database
    # --------------------------------------------------------------------- #
    database_url: str = "sqlite+aiosqlite:///./kartcompare.db"

    # --------------------------------------------------------------------- #
    # Guest cookie signing / privacy
    # --------------------------------------------------------------------- #
    # Used to sign the 'kc_guest' cookie. Override in production.
    secret_key: str = "dev-insecure-change-me"

    # Set Secure flag on the guest cookie (enable in production over HTTPS).
    cookie_secure: bool = False

    # Trust X-Forwarded-For for client IP extraction (enable behind a proxy).
    trust_proxy: bool = False

    # --------------------------------------------------------------------- #
    # Legal / consent versions (DPDP)
    # --------------------------------------------------------------------- #
    policy_version: str = "2026-06-20"
    terms_version: str = "2026-06-20"

    # Data retention window (days) for stored personal data.
    data_retention_days: int = 180


settings = Settings()
