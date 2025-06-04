from fastapi import APIRouter, status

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
    },
)


@router.post(
    '/register',
    response_model=TokenPairSchema,
    responses={
        status.HTTP_409_CONFLICT: {
            'message': "User with this email is already exists"
        }
    }
)
async def register(
    service: AuthServiceDep,
    req: RegisterWithEmailReq,
) -> TokenPairSchema:
    res, err = await service.register_with_email_provider(req=req)

    if err:
        raise err

    return res


@router.post(
    '/login',
    response_model=TokenPairSchema,
    responses={
        status.HTTP_404_NOT_FOUND: {
            'message': 'User with this email is not found',
        },
        status.HTTP_403_FORBIDDEN: {
            'message': 'Incorrect password'
        }
    }
)
async def login(
    service: AuthServiceDep,
    req: LoginWithEmailReq,
) -> TokenPairSchema:
    res, err = await service.login_user_with_email_provider(req=req)

    if err:
        raise err

    return res


@router.get(
    '/me',
    response_model=UserRes,
)
async def get_self(
    service: AuthServiceDep,
    user_id: UserIdDep,
) -> UserRes:
    res, err = await service.get_self(
        user_id=user_id,
    )

    if err:
        raise err

    return res
