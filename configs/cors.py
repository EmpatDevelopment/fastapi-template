from typing import List

from pydantic import Field

from .base import Config


class CorsConfig(Config):
    ALLOW_ORIGINS: List[str] = Field(..., description="CORS allowed origins")
    ALLOW_METHODS: List[str] = Field(..., description="CORS allowed methods")
    ALLOW_HEADERS: List[str] = Field(..., description="CORS allowed headers")

    class Config:
        env_prefix = 'CORS_'

