from pydantic import Field
from shared.schemas import Config
from shared.constants import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
)


class JWTConfig(Config):
    """JWT tokens configuration."""
    secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    algorithm: str = Field(..., alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=ACCESS_TOKEN_EXPIRE_MINUTES, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
