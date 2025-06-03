from .base import Config


class DatabaseConfig(Config):
    USER: str
    PASSWORD: str
    HOST: str
    PORT: int
    NAME: str

    @property
    def sync_url(self) -> str:
        return f'postgresql://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.NAME}'

    @property
    def async_url(self) -> str:
        return f'postgresql+asyncpg://{self.USER}:{self.PASSWORD}@{self.HOST}:{self.PORT}/{self.NAME}'

    class Config:
        env_prefix = 'DATABASE_'
