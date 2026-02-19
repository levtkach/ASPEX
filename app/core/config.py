from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn, ValidationInfo, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="Restaurant Booking API")
    port: int = Field(default=8001, ge=1, le=65535)
    debug: bool = Field(default=False)
    environment: Literal["development", "staging", "production"] = Field(default="development")

    database_url: PostgresDsn = Field(
        default="postgresql+asyncpg://user:password@localhost:5434/booking_db",
    )
    database_echo: bool = Field(default=False)

    jwt_secret_key: str = Field(default="change-me-in-production-use-long-secret")
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=60)

    redis_url: RedisDsn = Field(default="redis://localhost:6379/0")

    restaurant_open_hour: int = Field(default=12, ge=0, le=23)
    restaurant_close_hour: int = Field(default=22, ge=0, le=23)
    booking_slot_minutes: int = Field(default=120)
    cancel_cutoff_minutes: int = Field(default=60)

    @field_validator("restaurant_close_hour")
    @classmethod
    def close_after_open(cls, v: int, info: ValidationInfo) -> int:
        if "restaurant_open_hour" in info.data and v <= info.data["restaurant_open_hour"]:
            raise ValueError("час закрытия должен быть позже часа открытия")
        return v


@lru_cache
def get_settings():
    return Settings()
