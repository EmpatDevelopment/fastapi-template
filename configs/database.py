from pydantic import Field

from shared.schemas import Config


class DatabaseConfig(Config):
    """Database settings."""
    user: str = Field(..., description='database user', alias='DB_USER')
    password: str = Field(..., description='database password', alias='DB_PASSWORD')
    host: str = Field(default='localhost', description='database host', alias='DB_HOST')
    port: str = Field(default='5432', description='database port', alias='DB_PORT')
    name: str = Field(..., description='database name', alias='DB_NAME')

    @property
    def async_url(self) -> str:
        return f'postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}'
