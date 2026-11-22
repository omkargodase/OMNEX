from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "OMNEX"
    environment: str = "development"
    mock_market_data: bool = True
    database_url: str = "postgresql+asyncpg://omnex:omnex_dev@localhost:5432/omnex"
    database_owner_url: str = "postgresql+asyncpg://omnex_migrator:omnex_migrator@localhost:5432/omnex"
    session_secret: str = "change-this-development-session-secret"
    access_token_minutes: int = 15
    allowed_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
