from datetime import datetime
from typing import Any, Dict

import jwt

from shared.errors import ErrPermissionDenied, ExpErr
from shared.types import Ok, Result


def create_jwt_token(
    secret_key: str, algorithm: str, data: Dict[str, Any], expires: datetime
) -> str:
    to_encode = data.copy()
    to_encode.update({'exp': expires})
    encoded_jwt = jwt.encode(to_encode, secret_key, algorithm=algorithm)  # type: ignore
    return encoded_jwt


def verify_token(token: str, secret_key: str, algorithm: str) -> Result[Any, ExpErr]:
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])  # type: ignore
        return Ok(payload)
    except jwt.ExpiredSignatureError:
        return ErrPermissionDenied(
            origin=AssertionError('Token has expired'),
            message='Token has expired',
        ).as_result()
    except jwt.InvalidTokenError:
        return ErrPermissionDenied(
            origin=AssertionError('Invalid token'),
            message='Invalid token',
        ).as_result()
