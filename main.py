from router import api_v1_app

import uvicorn
from dotenv import load_dotenv
from app.admin.register import init_admin
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from shared.errors import (
    DataIntegrityError,
    NotFoundError,
    PermissionDeniedError,
    ServerSideError,
)

load_dotenv(".env")

app = FastAPI()

admin = init_admin()
admin.mount_to(app)

app.mount('/api/v1', api_v1_app)


@api_v1_app.exception_handler(DataIntegrityError)
def data_integrity_handler(_: Request, error: DataIntegrityError):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={'message': error.message},
    )


@api_v1_app.exception_handler(NotFoundError)
def not_found_handler(_: Request, error: NotFoundError):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={'message': error.message},
    )


@api_v1_app.exception_handler(ServerSideError)
def server_error_handler(*_):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={'message': 'Something went wrong'},
    )


@api_v1_app.exception_handler(PermissionDeniedError)
def permission_denied_handler(_: Request, err: PermissionDeniedError):
    return JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={'message': err.message},
    )


if __name__ == '__main__':
    uvicorn.run(
        'main:app', host='0.0.0.0', port=8000, reload=True
    )  # use for debugging
