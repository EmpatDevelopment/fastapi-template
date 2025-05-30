from typing import Callable, TypeVar

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_async_session

T = TypeVar('T')


def get_repo(repo_cls: Callable[[AsyncSession], T]) -> Callable[[], T]:
    def _(session: AsyncSession = Depends(get_async_session)) -> T:
        return repo_cls(session)

    return _
