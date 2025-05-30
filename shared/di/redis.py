import aioredis
from typing import AsyncGenerator
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from shared.di.configs import get_redis_config

redis_config = get_redis_config()


class RedisClient:
    def __init__(self):
        self.redis_url = redis_config.url
        self.redis_pool = None

    async def connect(self):
        self.redis_pool = await aioredis.create_redis_pool(self.redis_url)

    async def close(self):
        if self.redis_pool is not None:
            self.redis_pool.close()
            await self.redis_pool.wait_closed()

    async def set(self, key: str, value: str, expire: int | None = None):
        await self.redis_pool.set(key, value, expire=expire)

    async def get(self, key: str) -> str:
        value = await self.redis_pool.get(key)
        return value.decode() if value else None

    async def delete(self, key: str):
        return await self.redis_pool.delete(key)

    async def keys(self, value: str):
        return await self.redis_pool.keys(value)

    async def check_requests_limit(self, key_prefix: str, key_suffix: str, limit: int = CODES_LIMIT):
        keys = await self.keys(f"auth:{key_prefix}:{key_suffix}:*:*")
        return len(keys) < limit

    async def check_time_limit(self, key_prefix: str, key_suffix: str, limit: int = TIME_REQUEST_LIMIT) -> bool:
        keys = await self.keys(f"auth:{key_prefix}:{key_suffix}:*")
        now = datetime.now()
        for key in keys:
            _, _, _, _, timestamp = key.decode().split(":")
            time_passed = now - datetime.fromtimestamp(float(timestamp))
            if time_passed < timedelta(minutes=limit):
                return True
        return False


@asynccontextmanager
async def get_redis_db() -> AsyncGenerator:
    redis_client = RedisClient()
    try:
        await redis_client.connect()
        yield redis_client
    finally:
        await redis_client.close()
