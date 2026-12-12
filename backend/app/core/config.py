
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Literal

class Settings(BaseSettings):
    database_url: str = Field(repr=False)

    test_database_url: str | None = Field(
        default=None,
        repr=False
    )

    jwt_secret_key: str = Field(
        min_length=32,
        repr=False
    )

    jwt_algorithm: Literal["HS256"] = "HS256"

    access_token_expire_minutes: int = Field(
        default=30,
        gt=0
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        hide_input_in_errors=True
    )


settings = Settings()
