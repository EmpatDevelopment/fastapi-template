from functools import lru_cache

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from starlette.requests import Request

from configs import DatabaseConfig


@lru_cache
def get_admin_engine():
    config = DatabaseConfig() # type: ignore
    return create_async_engine(
        config.async_url,
        echo=True,
    )


@lru_cache
def get_admin_sessionmaker():
    return async_sessionmaker(
        bind=get_admin_engine(),
        class_=AsyncSession,
        expire_on_commit=False
    )


class AsyncSessionMiddleware:
    async def __call__(self, request: Request, call_next):
        session_maker = get_admin_sessionmaker()
        async with session_maker() as session:
            request.state.session = session
            try:
                response = await call_next(request)
                await session.commit()
                return response
            except Exception as e:
                await session.rollback()
                raise e
            finally:
                await session.close()
