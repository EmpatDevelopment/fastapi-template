from typing import Annotated, Optional

from fastapi import Depends
from fastapi.exceptions import HTTPException
from fastapi.openapi.models import HTTPBearer as HTTPBearerModel
from fastapi.security.http import HTTPAuthorizationCredentials, HTTPBase
from fastapi.security.utils import get_authorization_scheme_param
from starlette.requests import Request
from starlette.status import HTTP_401_UNAUTHORIZED

from shared import auth, errors

from .configs import JWTConfigDep


class HTTPBearer(HTTPBase):
    """Custom version of FastAPI HTTPBearer implementation.

    Basic implementation returns 403 if token is wrong or doesn't exists.
    This implementation return only 401 because it's more convinient with
    RFC-9110 (https://www.rfc-editor.org/rfc/rfc9110#status.401).
    """

    def __init__(
        self,
        *,
        bearerFormat: Optional[str] = None,
        scheme_name: Optional[str] = None,
        description: Optional[str] = None,
        auto_error: bool = True,
    ):
        self.model = HTTPBearerModel(bearerFormat=bearerFormat, description=description)
        self.scheme_name = scheme_name or self.__class__.__name__
        self.auto_error = auto_error

    async def __call__(
        self, request: Request
    ) -> Optional[HTTPAuthorizationCredentials]:
        authorization: str = request.headers.get('Authorization') # type: ignore
        scheme, credentials = get_authorization_scheme_param(authorization)
        if not (authorization and scheme and credentials):
            if self.auto_error:
                raise HTTPException(
                    status_code=HTTP_401_UNAUTHORIZED, detail='Not authenticated'
                )
            else:
                return None
        if scheme.lower() != 'bearer':
            if self.auto_error:
                raise HTTPException(
                    status_code=HTTP_401_UNAUTHORIZED,
                    detail='Invalid authentication credentials',
                )
            else:
                return None
        return HTTPAuthorizationCredentials(scheme=scheme, credentials=credentials)

bearer_scheme = HTTPBearer()

def _get_user_id(
    config: JWTConfigDep,
    token: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> int:
    data, err = auth.verify_token(
        secret_key=config.SECRET_KEY,
        algorithm=config.ALGORITHM,
        token=token.credentials,
    )

    if err:
        raise errors.ErrPermissionDenied(
            origin=AssertionError("Token is invalid"),
            message="Invalid token"
        )
    
    user_id = data.get("user_id")

    if user_id is None:
        raise errors.ErrPermissionDenied(
            origin=AssertionError("Token is invalid"),
            message="Invalid token"
        )
    
    return user_id

UserIdDep = Annotated[int, Depends(_get_user_id)]