import jwt
from fastapi import Security
from fastapi.security import OAuth2PasswordBearer
from fastapi.exceptions import HTTPException
from starlette.status import HTTP_401_UNAUTHORIZED
from datetime import timedelta
from typing import Any, Optional, Tuple, Union
from shared.utils import utcnow
from shared.di.configs import get_jwt_config

jwt_config = get_jwt_config()

SECRET_KEY = jwt_config.secret_key
ALGORITHM = jwt_config.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = jwt_config.access_token_expire_minutes

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token", auto_error=False)


class JWTManager:

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

    @staticmethod
    def create_access_token(data: dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        expire = utcnow() + expires_delta if expires_delta else utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt: str = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt

    @staticmethod
    def create_refresh_token(user_id: Union[str, int]) -> str:
        refresh_token: str = jwt.encode({"sub": str(user_id)}, SECRET_KEY, algorithm=ALGORITHM)
        return refresh_token

    def create_tokens(self, user_id: Union[str, int]) -> Tuple[str, str]:
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = self.create_access_token(data={"sub": str(user_id)}, expires_delta=access_token_expires)
        refresh_token = self.create_refresh_token(user_id)
        return access_token, refresh_token


def get_current_user_id(
    token: str | None = Security(oauth2_scheme)
) -> str | None:
    try:
        payload = JWTManager.decode_token(token)
        user_id: Optional[str] = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=HTTP_401_UNAUTHORIZED, detail="Invalid token: no subject"
            )
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=HTTP_401_UNAUTHORIZED, detail="Invalid or expired token"
        )