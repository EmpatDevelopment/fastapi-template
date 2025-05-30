from pydantic import Field
from shared.schemas import Config


class CorsConfig(Config):
    """Cors config."""

    allow_origins: list[str] = Field(description='CORS allowed origins', default=["*"], alias='CORS_ALLOW_ORIGINS')
    allow_methods: list[str] = Field(description='CORS allowed methods', default=["*"], alias='CORS_ALLOW_METHODS')
    allow_headers: list[str] = Field(description='CORS allowed headers', default=["*"], alias='CORS_ALLOW_HEADERS')
