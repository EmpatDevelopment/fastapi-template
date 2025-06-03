from fastapi import APIRouter, status
from fastapi_utils.cbv import cbv

from shared.di import UserIdDep

from .di import AuthServiceDep
from .schemas import (
    LoginWithEmailReq,
    RegisterWithEmailReq,
    TokenPairSchema,
    UserRes,
)

router = APIRouter(
    responses={
        status.HTTP_400_BAD_REQUEST: {
            'message': 'Invalid map data',
        },
        status.HTTP_403_FORBIDDEN: {
            'message': 'Forbidden. User does not have access to this map',
        },
        status.HTTP_404_NOT_FOUND: {
            'message': 'Map not found',
        },
    }
)


@cbv(router)
class AuthApi:
    service: AuthServiceDep

    @router.post(
        '/register',
        response_model=TokenPairSchema,
    )
    async def register(
        self,
        req: RegisterWithEmailReq,
    ) -> TokenPairSchema:
        res, err = await self.service.register_with_email_provider(
            req=req,
        )

        if err:
            raise err

        return res

    @router.post(
        '/login', 
        response_model=TokenPairSchema,
    )
    async def login(
        self,
        req: LoginWithEmailReq,
    ) -> TokenPairSchema:
        res, err = await self.service.login_user_with_email_provider(
            req=req,
        )

        if err:
            raise err

        return res

    @router.get(
        '/self', 
        response_model=UserRes,
    )
    async def get_self(
        self,
        user_id: UserIdDep,
    ) -> UserRes:
        res, err = await self.service.get_self(
            user_id=user_id,
        )

        if err:
            raise err

        return res