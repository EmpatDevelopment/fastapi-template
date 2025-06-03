from pydantic import Field

from .base import Config


class RedisConfig(Config):
    HOST: str = Field(..., description="redis host", alias="REDIS_HOST")
    PORT: int = Field(..., description="redis port", alias="REDIS_PORT")

    @property
    def url(self):
        return f"redis://{self.HOST}:{self.PORT}"
