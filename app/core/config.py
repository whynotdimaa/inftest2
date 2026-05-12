from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_title: str = "Todo API"
    app_version: str = "0.1.0"
    debug: bool = False

    # Database
    database_url: str = "sqlite+aiosqlite:///./todo.db"

    # Celery — uses Docker service name "redis"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"

    # Cleanup schedule (minutes)
    cleanup_interval_minutes: int = 10

    # Rate limiting
    rate_limit_default: str = "60/minute"
    rate_limit_write: str = "30/minute"

    # SMTP / Email
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    smtp_tls: bool = True
    email_enabled: bool = False   # set True after configuring SMTP creds


settings = Settings()
