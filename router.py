from fastapi import APIRouter, FastAPI, status

from app import (
    example_app,
)

api_v1_app = FastAPI()

api_v1_router = APIRouter(
    responses={
        status.HTTP_401_UNAUTHORIZED: {
            'message': 'Unauthorized',
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            'message': 'Something went wrong',
        },
    },
)

# api_v1_router.include_router(example_app.v1...., prefix='/example-app', tags=['Example App'])

__all__ = ['api_v1_app']
