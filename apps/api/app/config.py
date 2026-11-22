import secrets

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "OMNEX"
    environment: str = "development"
    mock_market_data: bool = True
    database_url: str = "postgresql+asyncpg://omnex@localhost:5432/omnex"
    database_owner_url: str = "postgresql+asyncpg://omnex_migrator@localhost:5432/omnex"
    session_secret: str = Field(default_factory=lambda: secrets.token_urlsafe(48))
    mfa_encryption_secret: str = Field(default_factory=lambda: secrets.token_urlsafe(48))
    access_token_minutes: int = 15
    refresh_token_days: int = 30
    allowed_origins: list[str] = ["http://localhost:3000"]

    @field_validator("mock_market_data")
    @classmethod
    def require_mock_market_data(cls, value: bool) -> bool:
        if not value:
            raise ValueError("Milestone 1 supports mock market data only")
        return value

    @property
    def secure_cookies(self) -> bool:
        return self.environment.lower() not in {"development", "test"}

    @model_validator(mode="after")
    def require_production_secrets(self):
        is_production = self.environment.lower() not in {"development", "test"}
        if self.session_secret == self.mfa_encryption_secret:
            raise ValueError("Session and MFA encryption secrets must be different")
        if is_production and (
            "session_secret" not in self.model_fields_set
            or "mfa_encryption_secret" not in self.model_fields_set
            or len(self.session_secret) < 32
            or len(self.mfa_encryption_secret) < 32
        ):
            raise ValueError("Production requires distinct, explicitly configured session and MFA secrets")
        return self


settings = Settings()
