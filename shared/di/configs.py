from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from configs import CorsConfig, DatabaseConfig, JWTConfig, Logs, RedisConfig


@lru_cache
def _get_db_config() -> DatabaseConfig:
    return DatabaseConfig()  # type: ignore


@lru_cache
def _get_logging_config() -> Logs:
    return Logs()  # type: ignore


@lru_cache
def _get_cors_config() -> CorsConfig:
    return CorsConfig()  # type: ignore


@lru_cache
def _get_redis_config() -> RedisConfig:
    return RedisConfig()  # type: ignore


@lru_cache
def _get_jwt_config() -> JWTConfig:
    return JWTConfig()  # type: ignore


DatabaseConfigDep = Annotated[DatabaseConfig, Depends(_get_db_config)]
LoggingConfigDep = Annotated[Logs, Depends(_get_logging_config)]
CorsConfigDep = Annotated[CorsConfig, Depends(_get_cors_config)]
RedisConfigDep = Annotated[RedisConfig, Depends(_get_redis_config)]
JWTConfigDep = Annotated[JWTConfig, Depends(_get_jwt_config)]
