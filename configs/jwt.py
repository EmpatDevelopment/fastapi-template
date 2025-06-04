from pydantic import Field

from .base import Config


class JWTConfig(Config):
    """JWT tokens configuration."""

    SECRET_KEY: str = Field(..., description='Secret key used to sign JWT tokens')
    ALGORITHM: str = Field(..., description='Algorithm used to sign JWT tokens')
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(
        ..., description='Access token lifetime in minutes'
    )
    REFRESH_TOKEN_EXPIRE_MINUTES: int = Field(
        ..., description='Refresh token lifetime in minutes'
    )

    class Config:
        env_prefix = 'JWT_'
