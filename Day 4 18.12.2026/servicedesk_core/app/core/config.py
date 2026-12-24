from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "ServiceDesk Core"
    DATABASE_URL: str = "sqlite+aiosqlite:///./servicedesk.db"
    SECRET_KEY: str = "super-secret-jwt-key-for-servicedesk-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
