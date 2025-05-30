from functools import lru_cache

from configs import DatabaseConfig, Logs, CorsConfig, RedisConfig, JWTConfig


@lru_cache
def get_db_config() -> DatabaseConfig:
    return DatabaseConfig()

@lru_cache
def get_logging_config() -> Logs:
    return Logs()

@lru_cache
def get_cors_config() -> CorsConfig:
    return CorsConfig()

@lru_cache
def get_redis_config() -> RedisConfig:
    return RedisConfig()

@lru_cache
def get_jwt_config() -> JWTConfig:
    return JWTConfig()

__all__ = [
    'get_db_config',
    'get_logging_config',
    'get_cors_config',
    'get_redis_config',
    'get_jwt_config',
    'DatabaseConfig',
    'Logs',
    'CorsConfig',
    'RedisConfig',
    'JWTConfig'
]