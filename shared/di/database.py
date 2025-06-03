from functools import lru_cache
from typing import Annotated, AsyncGenerator, Callable

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from .configs import DatabaseConfigDep


@lru_cache
def _get_async_engine(config: DatabaseConfigDep) -> AsyncEngine:
    return create_async_engine(
        config.async_url,
        echo=True,
    )


AsyncEngineDep = Annotated[AsyncEngine, Depends(_get_async_engine)]


@lru_cache
def _get_async_sessionmaker(engine: AsyncEngineDep) -> Callable[..., AsyncSession]:
    return async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
    )


AsyncSessionMakerDep = Annotated[
    Callable[..., AsyncSession], Depends(_get_async_sessionmaker)
]


async def _get_async_session(
    sessionmaker: AsyncSessionMakerDep,
) -> AsyncGenerator[AsyncSession, None]:
    async with sessionmaker() as session:
        yield session
        try:
            await session.commit()
        except Exception:
            await session.rollback()


AsyncSessionDep = Annotated[AsyncSession, Depends(_get_async_session)]
