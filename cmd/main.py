import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.admin.register import init_admin
from shared.errors import (
    ErrAlreadyExists,
    ErrDataIntegrity,
    ErrNotFound,
    ErrPermissionDenied,
    ErrServerSide,
)

from .router import api_v1_app

load_dotenv(".env")

app = FastAPI()

admin = init_admin()
admin.mount_to(app)

app.mount('/api/v1', api_v1_app)


@api_v1_app.exception_handler(ErrDataIntegrity)
def data_integrity_handler(_: Request, error: ErrDataIntegrity):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={'message': error.message},
    )

@api_v1_app.exception_handler(ErrAlreadyExists)
def already_exists_handler(_: Request, error: ErrAlreadyExists):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={'message': error.message},
    )


@api_v1_app.exception_handler(ErrNotFound)
def not_found_handler(_: Request, error: ErrNotFound):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={'message': error.message},
    )


@api_v1_app.exception_handler(ErrServerSide)
def server_error_handler(_: Request, error: ErrServerSide):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={'message': error.message},
    )


@api_v1_app.exception_handler(ErrPermissionDenied)
def permission_denied_handler(_: Request, err: ErrPermissionDenied):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={'message': err.message},
    )


if __name__ == '__main__':
    uvicorn.run(
        'main:app', host='0.0.0.0', port=8000, reload=True
    )  # use for debugging
