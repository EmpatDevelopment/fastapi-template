from pydantic import Field
from shared.schemas import Config


class RedisConfig(Config):
    """Redis settings."""
    host: str = Field(..., description="redis host", alias="REDIS_HOST")
    port: str = Field(..., description="redis port", alias="REDIS_PORT")

    @property
    def url(self):
        return "redis://{0}:{1}".format(
            self.host,
            self.port,
        )
