from typing import Annotated

from fastapi import Depends

from shared.di import AsyncSessionDep, JWTConfigDep

from .repo import AuthRepo
from .service import AuthService


def __get_repo(
    session: AsyncSessionDep,
) -> AuthRepo:
    return AuthRepo(session)


def __get_service(
    auth_config: JWTConfigDep,
    repo: AuthRepo = Depends(__get_repo),
) -> AuthService:
    return AuthService(repo, auth_config)


AuthServiceDep = Annotated[AuthService, Depends(__get_service)]
