from sqlalchemy import exists, insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from shared.errors import catch_database_errors
from shared.models import User

from .schemas import (
    CreateUserParams,
    UserCredsRes,
    UserRes,
)


class AuthRepo:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    @catch_database_errors
    async def create_user(
        self,
        params: CreateUserParams,
    ) -> int:
        query = (
            insert(User)
            .values(
                {
                    User.email: params.email,
                    User.hashed_password: params.hashed_password,
                    User.google_user_id: params.google_user_id,
                    User.apple_user_id: params.apple_user_id,
                    User.facebook_user_id: params.facebook_user_id,
                }
            )
            .returning(User.id)
        )

        result = await self.session.execute(query)
        user_id = result.scalar_one()
        return user_id

    @catch_database_errors
    async def get_user(
        self,
        *,
        user_id: int,
    ) -> UserRes:
        query = select(User.id, User.email).where(User.id == user_id)

        result = await self.session.execute(query)
        id_, email = result.one()

        return UserRes(
            id=id_,
            email=email,
        )

    @catch_database_errors
    async def get_user_creds(
        self,
        *,
        email: str | None = None,
    ) -> UserCredsRes:
        query = select(User.id, User.email, User.hashed_password).where(
            User.email == email
        )

        result = await self.session.execute(query)
        id_, email_, hashed_password = result.one()

        return UserCredsRes(
            id=id_,
            email=email_,
            hashed_password=hashed_password,
        )

    @catch_database_errors
    async def is_user_exists(
        self,
        *,
        email: str | None = None,
        google_user_id: str | None = None,
        apple_user_id: str | None = None,
        facebook_user_id: str | None = None,
    ) -> bool:
        query = select(User.id)

        if email:
            query = query.where(User.email == email)

        if google_user_id:
            query = query.where(User.google_user_id == google_user_id)

        if apple_user_id:
            query = query.where(User.apple_user_id == apple_user_id)

        if facebook_user_id:
            query = query.where(User.facebook_user_id == facebook_user_id)

        query = select(exists(query))

        result = await self.session.execute(query)
        return result.scalar_one()
