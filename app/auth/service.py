from datetime import UTC, datetime, timedelta

from configs import JWTConfig
from shared.auth import context, create_jwt_token
from shared.errors import (
    ErrAlreadyExists,
    ErrNotFound,
    ErrPermissionDenied,
    ErrServerSide,
    ExpErr,
)
from shared.types import Ok, Result

from .repo import AuthRepo
from .schemas import (
    CreateUserParams,
    LoginWithEmailReq,
    RegisterWithEmailReq,
    TokenPairSchema,
    UserRes,
)


class AuthService:
    def __init__(self, repo: AuthRepo, auth_config: JWTConfig) -> None:
        self.repo = repo
        self.auth_config = auth_config

    async def get_self(self, user_id: int) -> Result[UserRes, ExpErr]:
        user, err = await self.repo.get_user(user_id=user_id)

        if isinstance(err, ErrNotFound):
            return err.wrap_in(
                ErrNotFound,
                message='User not found.',
            ).as_result()

        if err:
            return err.wrap_in(
                ErrServerSide,
                message='Failed to get user.',
            ).as_result()

        result = UserRes(
            id=user.id,
            email=user.email,
        )

        return Ok(result)
    
    async def login_user_with_email_provider(
        self,
        *,
        req: LoginWithEmailReq,
    ) -> Result[TokenPairSchema, ExpErr]:
        user, err = await self.repo.get_user_creds(
            email=req.email,
        )

        if isinstance(err, ErrNotFound):
            return err.wrap_in(
                ErrNotFound,
                message="User not found",
            ).as_result()
        
        if err:
            return err.wrap_in(
                ErrServerSide,
                message='Failed to get user creds by email',
            ).as_result()
        
        is_password_valid = context.verify(req.password, user.hashed_password)
        
        if not is_password_valid:
            return ErrPermissionDenied(
                origin=AssertionError("Invalid password"),
                message="Invalid password",
            ).as_result()
        
        tokens = self.__create_token_pair(user.id)

        return Ok(tokens)
    
    async def register_with_email_provider(
        self,
        *,
        req: RegisterWithEmailReq,
    ) -> Result[TokenPairSchema, ExpErr]:
        password_hash = context.hash(req.password)

        user_params = CreateUserParams(
            email=req.email,
            hashed_password=password_hash,
            apple_user_id=None,
            facebook_user_id=None,
            google_user_id=None,
        )

        user_id, err = await self.repo.create_user(user_params)

        if isinstance(err, ErrAlreadyExists):
            return err.wrap_in(
                ErrAlreadyExists,
                message='User with this email already exists.',
            ).as_result()

        if err:
            return err.wrap_in(
                ErrServerSide,
                message='Failed to create user.',
            ).as_result()
        
        tokens = self.__create_token_pair(user_id)

        return Ok(tokens)
    

    def __create_token_pair(self, user_id: int) -> TokenPairSchema:
        access_token = create_jwt_token(
            secret_key=self.auth_config.SECRET_KEY,
            algorithm=self.auth_config.ALGORITHM,
            data={'user_id': user_id, 'type': 'access'},
            expires=datetime.now(UTC) + timedelta(minutes=self.auth_config.ACCESS_TOKEN_EXPIRE_MINUTES),
        )

        refresh_token = create_jwt_token(
            secret_key=self.auth_config.SECRET_KEY,
            algorithm=self.auth_config.ALGORITHM,
            data={'user_id': user_id, 'type': 'refresh'},
            expires=datetime.now(UTC) + timedelta(minutes=self.auth_config.REFRESH_TOKEN_EXPIRE_MINUTES),
        )

        token_pair = TokenPairSchema(
            access_token=access_token,
            refresh_token=refresh_token,
        )

        return token_pair